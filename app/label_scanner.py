"""Hardened wine-label upload sanitization, SSRF guard, and Vision providers."""

from __future__ import annotations

import base64
import io
import ipaddress
import json
import re
import unicodedata
from typing import TYPE_CHECKING, Any, Protocol
from urllib.parse import urlparse

import httpx
from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel, Field

from app.schemas import LabelMatchCandidate, LabelScanResponse, WineProfile, WineType
from app.security import MAX_LABEL_UPLOAD_BYTES

if TYPE_CHECKING:
    from app.database import Settings

_CHUNK_SIZE = 64 * 1024
_MAX_IMAGE_PIXELS = 25_000_000
_MAX_VISION_EDGE_PX = 1600
_LOOPBACK_HOSTS: frozenset[str] = frozenset({"localhost", "127.0.0.1", "::1"})
_METADATA_HOSTS: frozenset[str] = frozenset(
    {
        "169.254.169.254",
        "169.254.170.2",
        "fd00:ec2::254",
        "metadata.google.internal",
        "metadata.goog",
    }
)
_WINE_TYPE_ALIASES: dict[str, WineType] = {
    "red": WineType.RED,
    "tinto": WineType.RED,
    "white": WineType.WHITE,
    "blanco": WineType.WHITE,
    "sparkling": WineType.SPARKLING,
    "espumoso": WineType.SPARKLING,
    "cava": WineType.SPARKLING,
    "champagne": WineType.SPARKLING,
    "rose": WineType.ROSE,
    "rosado": WineType.ROSE,
    "fortified": WineType.FORTIFIED,
    "generoso": WineType.FORTIFIED,
    "sherry": WineType.FORTIFIED,
    "vermouth": WineType.VERMOUTH,
    "vermut": WineType.VERMOUTH,
}

_LABEL_EXTRACTION_PROMPT = (
    "Analiza la etiqueta de esta botella de vino y devuelve únicamente un objeto JSON "
    "con las claves: name (string|null), winery (string|null), vintage (int|null), "
    "appellation (string|null), country (string|null), grape (string|null), "
    "wine_type ('Red'|'White'|'Sparkling'|'Rose'|'Fortified'|'Vermouth'|null), "
    "confidence (float 0.0-1.0). No inventes datos que no sean legibles."
)

Image.MAX_IMAGE_PIXELS = _MAX_IMAGE_PIXELS


class LabelScannerError(RuntimeError):
    """Raised when the vision provider returns an invalid or unusable payload."""


class LabelScannerUnavailableError(LabelScannerError):
    """Raised when the configured vision provider cannot be reached."""


class ExtractedLabelData(BaseModel):
    """Validated intermediate output returned by a VisionLabelProvider."""

    name: str | None = None
    winery: str | None = None
    vintage: int | None = Field(default=None, ge=1900, le=2100)
    appellation: str | None = None
    country: str | None = None
    grape: str | None = None
    wine_type: WineType | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    provider: str = "stub"


class VisionLabelProvider(Protocol):
    """Injectable protocol for local or stub wine-label vision extractors."""

    def extract_label(
        self, webp_bytes: bytes, filename_hint: str = ""
    ) -> ExtractedLabelData:
        """Extract structured bottle metadata from sanitized WebP bytes."""
        ...


def _normalize_text(value: str) -> str:
    """Fold accents and lowercase text for deterministic comparisons."""
    decomposed = unicodedata.normalize("NFKD", value)
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", ascii_only).lower().strip()


def detect_label_image_mime(data: bytes) -> str | None:
    """Detect supported raster MIME types (JPEG, PNG, WebP) from magic bytes."""
    if len(data) < 12:
        return None
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


async def read_bounded_upload(
    file: UploadFile, max_bytes: int = MAX_LABEL_UPLOAD_BYTES
) -> bytes:
    """Stream-read an uploaded file with a strict maximum byte ceiling."""
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await file.read(_CHUNK_SIZE)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=(
                    "La imagen supera el tamaño máximo permitido "
                    f"({max_bytes // (1024 * 1024)} MiB)."
                ),
            )
        chunks.append(chunk)
    return b"".join(chunks)


def sanitize_label_image_to_webp(raw_bytes: bytes) -> bytes:
    """Re-encode JPEG/PNG/WebP to clean WebP stripping all EXIF/GPS/XMP metadata."""
    try:
        with Image.open(io.BytesIO(raw_bytes)) as opened:
            opened.load()
            width, height = opened.size
            if width <= 0 or height <= 0 or width * height > _MAX_IMAGE_PIXELS:
                raise ValueError("Invalid image dimensions.")
            transposed = ImageOps.exif_transpose(opened)
            mode = "RGBA" if transposed.mode in ("RGBA", "LA", "P") else "RGB"
            converted = transposed.convert(mode)
            if max(converted.size) > _MAX_VISION_EDGE_PX:
                converted.thumbnail((_MAX_VISION_EDGE_PX, _MAX_VISION_EDGE_PX))
            clean_image = Image.new(mode, converted.size)
            clean_image.paste(converted)
            out_buf = io.BytesIO()
            clean_image.save(out_buf, format="WEBP", quality=85, method=4)
            return out_buf.getvalue()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(
            status_code=415,
            detail="El archivo no contiene una imagen válida o está corrupto.",
        ) from None


async def validate_and_sanitize_label_upload(
    file: UploadFile, max_bytes: int = MAX_LABEL_UPLOAD_BYTES
) -> bytes:
    """Validate upload bounds and magic bytes, then strip EXIF via WebP re-encoding."""
    raw_bytes = await read_bounded_upload(file, max_bytes=max_bytes)
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="El archivo subido está vacío.")
    if detect_label_image_mime(raw_bytes) is None:
        raise HTTPException(
            status_code=415,
            detail="Formato no soportado (usa JPEG, PNG o WebP).",
        )
    return sanitize_label_image_to_webp(raw_bytes)


def _check_ip_literal(
    host_lower: str,
    addr: ipaddress.IPv4Address | ipaddress.IPv6Address,
    allowlist: frozenset[str],
) -> None:
    """Validate an IP literal host against SSRF rules."""
    if addr.is_link_local or addr.is_multicast or addr.is_unspecified:
        raise ValueError(f"Blocked non-routable or metadata IP host '{host_lower}'.")
    if addr.is_loopback:
        return
    if addr.is_private and host_lower in allowlist:
        return
    if host_lower in allowlist:
        return
    raise ValueError(f"Ollama host '{host_lower}' is not allowed by SSRF policy.")


def _validate_host_against_ssrf(host_lower: str, allowlist: frozenset[str]) -> None:
    """Ensure target host is loopback or explicitly allowlisted (never metadata)."""
    if host_lower in _METADATA_HOSTS:
        raise ValueError(f"Blocked metadata host '{host_lower}' in Ollama URL.")
    if host_lower == "host.docker.internal" and host_lower in allowlist:
        return
    if host_lower.endswith(".internal"):
        raise ValueError(f"Blocked metadata host '{host_lower}' in Ollama URL.")
    if host_lower in _LOOPBACK_HOSTS:
        return
    try:
        ip_obj = ipaddress.ip_address(host_lower)
    except ValueError:
        if host_lower in allowlist:
            return
        raise ValueError(
            f"Ollama host '{host_lower}' is not in the configured allowlist."
        ) from None
    _check_ip_literal(host_lower, ip_obj, allowlist)


def validate_ollama_base_url(
    base_url: str,
    allowed_hosts: frozenset[str] = frozenset(),
) -> str:
    """Validate Ollama endpoint URL against SSRF, scheme, and metadata attacks."""
    cleaned = base_url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(
            f"Invalid Ollama URL scheme '{parsed.scheme}'; expected http or https."
        )
    if parsed.username or parsed.password:
        raise ValueError("Ollama URL must not include embedded credentials.")
    hostname = parsed.hostname
    if not hostname:
        raise ValueError("Ollama URL must specify a valid hostname.")
    _validate_host_against_ssrf(
        hostname.lower(),
        frozenset(h.strip().lower() for h in allowed_hosts if h.strip()),
    )
    return cleaned


def _parse_optional_str(raw: object) -> str | None:
    """Convert non-empty JSON values into stripped strings."""
    if raw is None:
        return None
    text = str(raw).strip()
    return text if text and text.lower() != "null" else None


def _parse_optional_vintage(raw: object) -> int | None:
    """Extract a valid 1900-2100 vintage year from JSON field value."""
    if raw is None or isinstance(raw, bool):
        return None
    match = re.search(r"(19\d{2}|20\d{2}|2100)", str(raw))
    if not match:
        return None
    year = int(match.group(1))
    return year if 1900 <= year <= 2100 else None


def _parse_optional_wine_type(raw: object) -> WineType | None:
    """Normalize multilingual wine type strings into WineType enum."""
    cleaned = _parse_optional_str(raw)
    if cleaned is None:
        return None
    key = _normalize_text(cleaned)
    if key in _WINE_TYPE_ALIASES:
        return _WINE_TYPE_ALIASES[key]
    for alias, wtype in _WINE_TYPE_ALIASES.items():
        if alias in key:
            return wtype
    return None


def _parse_confidence(raw: object) -> float:
    """Clamp confidence value into [0.0, 1.0]."""
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return round(max(0.0, min(1.0, float(raw))), 2)
    try:
        return round(max(0.0, min(1.0, float(str(raw)))), 2)
    except (TypeError, ValueError):
        return 0.0


def _parse_json_object(raw_text: str) -> dict[str, Any]:
    """Parse JSON object even when wrapped in markdown code fences."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.I)
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("Expected JSON object from vision model.")
    return parsed


def _build_extracted_from_dict(
    payload: dict[str, Any], provider_name: str
) -> ExtractedLabelData:
    """Convert raw decoded JSON dictionary into validated ExtractedLabelData."""
    return ExtractedLabelData(
        name=_parse_optional_str(payload.get("name")),
        winery=_parse_optional_str(payload.get("winery")),
        vintage=_parse_optional_vintage(payload.get("vintage")),
        appellation=_parse_optional_str(payload.get("appellation")),
        country=_parse_optional_str(payload.get("country")),
        grape=_parse_optional_str(payload.get("grape")),
        wine_type=_parse_optional_wine_type(payload.get("wine_type")),
        confidence=_parse_confidence(payload.get("confidence")),
        provider=provider_name,
    )


class OllamaVisionLabelProvider:
    """Local Ollama multimodal vision extractor with SSRF protection."""

    def __init__(
        self,
        base_url: str,
        model: str = "qwen2.5vl:7b",
        timeout_seconds: float = 30.0,
        allowed_hosts: frozenset[str] = frozenset(),
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._base_url = validate_ollama_base_url(base_url, allowed_hosts=allowed_hosts)
        self._model = model.strip() or "qwen2.5vl:7b"
        self._timeout = max(1.0, float(timeout_seconds))
        self._transport = transport

    def extract_label(
        self, webp_bytes: bytes, filename_hint: str = ""
    ) -> ExtractedLabelData:
        """Send sanitized WebP bytes to Ollama /api/chat and parse JSON output."""
        _ = filename_hint
        encoded_image = base64.b64encode(webp_bytes).decode("ascii")
        request_body = {
            "model": self._model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.1},
            "messages": [
                {
                    "role": "user",
                    "content": _LABEL_EXTRACTION_PROMPT,
                    "images": [encoded_image],
                }
            ],
        }
        url = f"{self._base_url}/api/chat"
        try:
            with httpx.Client(
                timeout=self._timeout,
                follow_redirects=False,
                transport=self._transport,
            ) as client:
                response = client.post(url, json=request_body)
        except httpx.HTTPError as exc:
            raise LabelScannerUnavailableError(
                f"Ollama vision endpoint unavailable: {exc}"
            ) from exc

        if response.status_code != 200:
            raise LabelScannerUnavailableError(
                f"Ollama returned HTTP {response.status_code}."
            )

        try:
            envelope = response.json()
            raw_content = str(envelope["message"]["content"])
            parsed = _parse_json_object(raw_content)
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise LabelScannerError(
                f"Invalid JSON payload from Ollama vision model: {exc}"
            ) from exc

        return _build_extracted_from_dict(parsed, f"ollama:{self._model}")


_STUB_FIXTURES: tuple[tuple[str, ExtractedLabelData], ...] = (
    (
        "carabal",
        ExtractedLabelData(
            name="Carabal Rasgo",
            winery="Bodegas Carabal",
            vintage=2019,
            appellation="D.O. Ribera del Guadiana",
            country="España",
            grape="Tempranillo, Syrah",
            wine_type=WineType.RED,
            confidence=0.92,
            provider="stub:offline",
        ),
    ),
    (
        "gramona",
        ExtractedLabelData(
            name="Gramona Imperial",
            winery="Gramona",
            vintage=2019,
            appellation="Corpinnat",
            country="España",
            grape="Xarel·lo, Macabeo",
            wine_type=WineType.SPARKLING,
            confidence=0.95,
            provider="stub:offline",
        ),
    ),
)

_DEFAULT_STUB_DATA = ExtractedLabelData(
    name="Viña Ardanza Reserva",
    winery="La Rioja Alta, S.A.",
    vintage=2017,
    appellation="D.O.Ca. Rioja",
    country="España",
    grape="Tempranillo, Garnacha",
    wine_type=WineType.RED,
    confidence=0.94,
    provider="stub:offline",
)


class StubVisionLabelProvider:
    """Deterministic offline vision extractor for CI tests and local demos."""

    def extract_label(
        self, webp_bytes: bytes, filename_hint: str = ""
    ) -> ExtractedLabelData:
        """Return deterministic label metadata keyed by filename hint."""
        _ = webp_bytes
        hint = _normalize_text(filename_hint)
        for keyword, fixture in _STUB_FIXTURES:
            if keyword in hint:
                return fixture.model_copy()
        return _DEFAULT_STUB_DATA.model_copy()


def _parse_allowed_hosts(raw_csv: str, base_url: str) -> frozenset[str]:
    """Build SSRF allowlist combining explicit env entries and configured base host."""
    hosts = {item.strip().lower() for item in raw_csv.split(",") if item.strip()}
    parsed_host = urlparse(base_url).hostname
    if parsed_host:
        hosts.add(parsed_host.lower())
    return frozenset(hosts)


def build_vision_provider(settings: Settings) -> VisionLabelProvider:
    """Instantiate configured vision label provider from application settings."""
    if settings.vision_provider == "stub":
        return StubVisionLabelProvider()
    allowlist = _parse_allowed_hosts(
        settings.ollama_allowed_hosts, settings.ollama_base_url
    )
    return OllamaVisionLabelProvider(
        base_url=settings.ollama_base_url,
        model=settings.ollama_vision_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        allowed_hosts=allowlist,
    )


def _token_overlap_score(ex_name: str, wine_name: str) -> float:
    """Compute token-overlap similarity score between two normalized wine names."""
    ex_tokens = {t for t in ex_name.split() if len(t) >= 3}
    w_tokens = {t for t in wine_name.split() if len(t) >= 3}
    if not ex_tokens or not w_tokens:
        return 0.0
    overlap = len(ex_tokens & w_tokens) / max(len(ex_tokens), len(w_tokens))
    return 0.35 * overlap


def _score_name_match(ex_name: str, wine_name: str) -> float:
    """Compute deterministic similarity contribution from commercial wine name."""
    if not ex_name:
        return 0.0
    if ex_name == wine_name:
        return 0.55
    if ex_name in wine_name or wine_name in ex_name:
        return 0.42
    return _token_overlap_score(ex_name, wine_name)


def _pair_matches(left: str, right: str) -> bool:
    """Return True when both strings are non-empty and one contains the other."""
    return bool(left and right and (left in right or right in left))


def _score_catalog_match(
    extracted: ExtractedLabelData,
    wine: WineProfile,
) -> float:
    """Compute deterministic [0.0, 1.0] similarity between extracted text and wine."""
    score = _score_name_match(
        _normalize_text(extracted.name or ""), _normalize_text(wine.name)
    )
    if _pair_matches(
        _normalize_text(extracted.winery or ""), _normalize_text(wine.winery)
    ):
        score += 0.25
    if extracted.vintage is not None and extracted.vintage == wine.vintage:
        score += 0.12
    if _pair_matches(
        _normalize_text(extracted.appellation or ""), _normalize_text(wine.appellation)
    ):
        score += 0.08
    return round(min(1.0, score), 3)


def find_catalog_matches(
    extracted: ExtractedLabelData,
    wines: list[WineProfile],
    limit: int = 5,
    min_score: float = 0.35,
) -> list[LabelMatchCandidate]:
    """Return top matching catalog wines for Human-in-the-Loop confirmation."""
    scored: list[tuple[float, WineProfile]] = []
    for wine in wines:
        match_score = _score_catalog_match(extracted, wine)
        if match_score >= min_score:
            scored.append((match_score, wine))
    scored.sort(key=lambda item: (-item[0], item[1].name))
    return [
        LabelMatchCandidate(
            wine_id=wine.id,
            name=wine.name,
            winery=wine.winery,
            vintage=wine.vintage,
            appellation=wine.appellation,
            country=wine.country,
            wine_type=wine.wine_type,
            price_eur=wine.price_eur,
            match_score=score,
        )
        for score, wine in scored[:limit]
    ]


def build_label_scan_response(
    extracted: ExtractedLabelData,
    sanitized_size_bytes: int,
    wines: list[WineProfile],
) -> LabelScanResponse:
    """Assemble final API response combining extracted fields and catalog matches."""
    return LabelScanResponse(
        name=extracted.name,
        winery=extracted.winery,
        vintage=extracted.vintage,
        appellation=extracted.appellation,
        country=extracted.country,
        grape=extracted.grape,
        wine_type=extracted.wine_type,
        confidence=extracted.confidence,
        provider=extracted.provider,
        sanitized_mime_type="image/webp",
        sanitized_size_bytes=sanitized_size_bytes,
        exif_stripped=True,
        catalog_matches=find_catalog_matches(extracted, wines),
    )
