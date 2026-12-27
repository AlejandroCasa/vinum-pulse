"""Tests for 2026-W53 P0: label scanner HITL, EXIF strip, uncork bias, Triad bridge."""

from __future__ import annotations

import io
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pytest import MonkeyPatch
from sqlalchemy.orm import Session, sessionmaker

import app.main as main_module
from app.database import Settings, create_db_engine
from app.gastronomy_bridge import build_triad_dinner_links, sanitize_http_base_url
from app.label_scanner import (
    ExtractedLabelData,
    LabelScannerError,
    LabelScannerUnavailableError,
    OllamaVisionLabelProvider,
    StubVisionLabelProvider,
    build_vision_provider,
    sanitize_label_image_to_webp,
    validate_ollama_base_url,
)
from app.schemas import (
    DishPairingRequest,
    EveningMenuRequest,
    SensoryRadar,
    WineType,
)
from app.security import MAX_BODY_BYTES, MAX_LABEL_UPLOAD_BYTES
from app.sensory_feedback import (
    MAX_SENSORY_BIAS,
    apply_sensory_bias,
    compute_sensory_bias_from_samples,
)
from app.sommelier import SommelierEngine, init_db

client = TestClient(main_module.app)


def _make_image_bytes(fmt: str = "JPEG", with_exif: bool = False) -> bytes:
    """Create a small valid raster image in memory, optionally with EXIF/GPS tags."""
    img = Image.new("RGB", (64, 64), color=(107, 29, 40))
    buf = io.BytesIO()
    if fmt == "JPEG" and with_exif:
        exif = img.getexif()
        exif[0x010F] = "SecretCameraMake"
        exif[0x0110] = "SecretModelX"
        exif[0x013B] = "AlejandroGPSLeak"
        exif[0x8825] = {1: "N", 2: (40, 25, 0), 3: "W", 4: (3, 42, 0)}
        img.save(buf, format="JPEG", exif=exif.tobytes())
    else:
        img.save(buf, format=fmt)
    return buf.getvalue()


def _isolated_engine() -> SommelierEngine:
    """Create a fresh in-memory SQLite SommelierEngine seeded with catalog data."""
    db_engine = create_db_engine("sqlite:///:memory:")
    factory = sessionmaker(
        bind=db_engine, autoflush=False, expire_on_commit=False, class_=Session
    )
    init_db(db_engine, factory)
    return SommelierEngine(
        session_factory=factory,
        mise_en_place_base_url="http://127.0.0.1:8001",
        larder_ledger_base_url="http://127.0.0.1:8002",
    )


def test_label_sanitizer_strips_exif_and_gps_metadata(tmp_path: Path) -> None:
    """Verify WebP re-encoding strips all EXIF, camera, and GPS OSINT metadata."""
    raw_jpeg = _make_image_bytes("JPEG", with_exif=True)
    with Image.open(io.BytesIO(raw_jpeg)) as before_img:
        assert len(before_img.getexif()) >= 3

    clean_webp = sanitize_label_image_to_webp(raw_jpeg)
    assert clean_webp[:4] == b"RIFF"
    assert clean_webp[8:12] == b"WEBP"

    with Image.open(io.BytesIO(clean_webp)) as after_img:
        assert len(after_img.getexif()) == 0
        assert "exif" not in after_img.info
        assert "icc_profile" not in after_img.info

    exiftool_bin = shutil.which("exiftool")
    if exiftool_bin:
        out_path = tmp_path / "sanitized.webp"
        out_path.write_bytes(clean_webp)
        proc = subprocess.run(
            [exiftool_bin, "-j", str(out_path)],
            capture_output=True,
            text=True,
            check=True,
        )
        metadata: list[dict[str, Any]] = json.loads(proc.stdout)
        keys = {k.lower() for k in metadata[0]}
        assert not any(
            bad in key for key in keys for bad in ("gps", "make", "model", "artist")
        )


def test_scan_label_endpoint_stub_matches_catalog_and_enforces_limits(
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify POST /api/v1/wines/scan-label validation, EXIF strip, and matching."""
    isolated = _isolated_engine()
    monkeypatch.setattr(main_module, "sommelier", isolated)
    prev_provider = getattr(main_module.app.state, "vision_provider", None)
    main_module.app.state.vision_provider = StubVisionLabelProvider()
    try:
        jpeg_bytes = _make_image_bytes("JPEG", with_exif=True)
        res = client.post(
            "/api/v1/wines/scan-label",
            files={"file": ("ardanza-label.jpg", jpeg_bytes, "image/jpeg")},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["name"] == "Viña Ardanza Reserva"
        assert body["winery"] == "La Rioja Alta, S.A."
        assert body["vintage"] == 2017
        assert body["wine_type"] == "Red"
        assert body["confidence"] >= 0.9
        assert body["sanitized_mime_type"] == "image/webp"
        assert body["exif_stripped"] is True
        assert len(body["catalog_matches"]) >= 1
        assert body["catalog_matches"][0]["wine_id"] == "vina-ardanza-reserva"

        # Filename hint matching Carabal Rasgo 2019 (stacked branch continuity)
        png_bytes = _make_image_bytes("PNG")
        res_carabal = client.post(
            "/api/v1/wines/scan-label",
            files={"file": ("carabal-rasgo.png", png_bytes, "image/png")},
        )
        assert res_carabal.status_code == 200
        carabal_body = res_carabal.json()
        assert carabal_body["name"] == "Carabal Rasgo"
        assert any("carabal" in m["wine_id"] for m in carabal_body["catalog_matches"])

        # WebP input is accepted
        webp_bytes = _make_image_bytes("WEBP")
        res_webp = client.post(
            "/api/v1/wines/scan-label",
            files={"file": ("gramona.webp", webp_bytes, "image/webp")},
        )
        assert res_webp.status_code == 200
        assert res_webp.json()["wine_type"] == "Sparkling"
    finally:
        main_module.app.state.vision_provider = prev_provider

    # Empty, spoofed MIME / SVG, corrupt JPEG, GIF rejected
    assert (
        client.post(
            "/api/v1/wines/scan-label",
            files={"file": ("empty.jpg", b"", "image/jpeg")},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/v1/wines/scan-label",
            files={
                "file": ("evil.svg", b"<svg onload=alert(1)></svg>", "image/svg+xml")
            },
        ).status_code
        == 415
    )
    assert (
        client.post(
            "/api/v1/wines/scan-label",
            files={
                "file": ("corrupt.jpg", b"\xff\xd8\xff\xe0corruptbytes!", "image/jpeg")
            },
        ).status_code
        == 415
    )
    gif_bytes = _make_image_bytes("GIF")
    assert (
        client.post(
            "/api/v1/wines/scan-label",
            files={"file": ("anim.gif", gif_bytes, "image/gif")},
        ).status_code
        == 415
    )

    # Oversized upload (> 5 MiB) returns 413
    too_big = b"\xff\xd8\xff\xe0" + b"0" * (MAX_LABEL_UPLOAD_BYTES + 1024)
    assert (
        client.post(
            "/api/v1/wines/scan-label",
            files={"file": ("huge.jpg", too_big, "image/jpeg")},
        ).status_code
        == 413
    )

    # Standard JSON routes keep strict 32 KiB limit
    assert (
        client.post(
            "/api/v1/cellar",
            json={
                "wine_id": "vina-ardanza-reserva",
                "notes": "a" * (MAX_BODY_BYTES + 500),
            },
        ).status_code
        == 413
    )


def test_ollama_ssrf_guard_and_provider_contract(monkeypatch: MonkeyPatch) -> None:
    """Verify SSRF allowlist blocking and Ollama HTTP JSON contract parsing."""
    assert (
        validate_ollama_base_url("http://127.0.0.1:11434/") == "http://127.0.0.1:11434"
    )
    assert (
        validate_ollama_base_url("http://localhost:11434") == "http://localhost:11434"
    )
    assert (
        validate_ollama_base_url(
            "http://192.168.1.40:11434", allowed_hosts=frozenset({"192.168.1.40"})
        )
        == "http://192.168.1.40:11434"
    )

    for bad_url in (
        "file:///etc/passwd",
        "http://user:pass@127.0.0.1:11434",
        "http://169.254.169.254/latest/meta-data",
        "http://metadata.google.internal",
        "http://10.0.0.12:11434",
        "https://attacker.example.com",
        "http://",
    ):
        with pytest.raises(ValueError):
            validate_ollama_base_url(bad_url)

    def ok_handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content.decode("utf-8"))
        assert payload["model"] == "qwen2.5vl:7b"
        assert len(payload["messages"][0]["images"]) == 1
        inner = {
            "name": "Pago de Carraovejas",
            "winery": "Pago de Carraovejas",
            "vintage": "Añada 2021",
            "appellation": "D.O. Ribera del Duero",
            "country": "España",
            "grape": "Tinto Fino",
            "wine_type": "Tinto",
            "confidence": 0.88,
        }
        return httpx.Response(
            200,
            json={"message": {"content": f"```json\n{json.dumps(inner)}\n```"}},
        )

    provider = OllamaVisionLabelProvider(
        base_url="http://127.0.0.1:11434",
        transport=httpx.MockTransport(ok_handler),
    )
    clean_webp = sanitize_label_image_to_webp(_make_image_bytes("JPEG"))
    parsed = provider.extract_label(clean_webp)
    assert parsed.name == "Pago de Carraovejas"
    assert parsed.vintage == 2021
    assert parsed.wine_type == WineType.RED
    assert parsed.confidence == 0.88

    # Error handling: 500 -> unavailable (503), invalid JSON -> error (502)
    err_500 = OllamaVisionLabelProvider(
        base_url="http://127.0.0.1:11434",
        transport=httpx.MockTransport(lambda _r: httpx.Response(500)),
    )
    with pytest.raises(LabelScannerUnavailableError):
        err_500.extract_label(clean_webp)

    err_json = OllamaVisionLabelProvider(
        base_url="http://127.0.0.1:11434",
        transport=httpx.MockTransport(
            lambda _r: httpx.Response(200, json={"message": {"content": "not-json"}})
        ),
    )
    with pytest.raises(LabelScannerError):
        err_json.extract_label(clean_webp)

    # API maps unavailable -> 503 and invalid JSON -> 502
    isolated = _isolated_engine()
    monkeypatch.setattr(main_module, "sommelier", isolated)
    prev_provider = getattr(main_module.app.state, "vision_provider", None)
    try:
        main_module.app.state.vision_provider = err_500
        assert (
            client.post(
                "/api/v1/wines/scan-label",
                files={"file": ("label.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
            ).status_code
            == 503
        )
        main_module.app.state.vision_provider = err_json
        assert (
            client.post(
                "/api/v1/wines/scan-label",
                files={"file": ("label.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
            ).status_code
            == 502
        )
    finally:
        main_module.app.state.vision_provider = prev_provider

    assert isinstance(
        build_vision_provider(Settings(vision_provider="stub")), StubVisionLabelProvider
    )
    assert isinstance(
        build_vision_provider(Settings(vision_provider="ollama")),
        OllamaVisionLabelProvider,
    )


def test_uncork_consume_feedback_bounds_and_pairing_bias(
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify POST /api/v1/cellar/{id}/consume stock safety and bounded 5D bias."""
    isolated = _isolated_engine()
    monkeypatch.setattr(main_module, "sommelier", isolated)

    # Zero feedback keeps bias identically 0 and preserves pairing contracts
    empty_bias = compute_sensory_bias_from_samples([])
    assert empty_bias.sample_count == 0
    assert empty_bias.body == 0.0
    baseline = isolated.recommend_pairing(
        DishPairingRequest(dish_id="chuleton-brasa", max_budget_eur=60.0)
    )
    assert baseline.sensory_bias_applied is False

    # Extreme ratings saturate strictly within [-MAX_SENSORY_BIAS, +MAX_SENSORY_BIAS]
    extreme = compute_sensory_bias_from_samples([(5, 10.0, 10.0, 10.0, 10.0, 10.0)] * 5)
    for dim in (
        extreme.body,
        extreme.acidity,
        extreme.tannins,
        extreme.fruit,
        extreme.oak,
    ):
        assert -MAX_SENSORY_BIAS <= dim <= MAX_SENSORY_BIAS
    shifted = apply_sensory_bias(
        SensoryRadar(body=9.8, acidity=5.0, tannins=5.0, fruit=5.0, oak=5.0),
        extreme,
    )
    assert shifted.body == 10.0

    # Add 2 bottles, uncork 1 with 5-star note, verify stock + 409 guard + depletion
    added = client.post(
        "/api/v1/cellar",
        json={
            "wine_id": "vina-ardanza-reserva",
            "quantity": 2,
            "purchase_price_eur": 34.0,
        },
    )
    assert added.status_code == 200
    item_id = added.json()["id"]

    c1 = client.post(
        f"/api/v1/cellar/{item_id}/consume",
        json={
            "quantity": 1,
            "personal_rating": 5,
            "tasting_notes": "Sedoso y complejo.",
        },
    )
    assert c1.status_code == 200
    body1 = c1.json()
    assert body1["status"] == "decremented"
    assert body1["remaining_quantity"] == 1
    assert body1["personal_rating"] == 5
    assert body1["sensory_bias"]["sample_count"] == 1

    # Negative stock prevention -> 409 Conflict
    over = client.post(
        f"/api/v1/cellar/{item_id}/consume",
        json={"quantity": 2},
    )
    assert over.status_code == 409
    assert client.get("/api/v1/cellar").json()[0]["quantity"] == 1

    # Depleting last bottle preserves sensory feedback history for pairing/veladas
    c2 = client.post(f"/api/v1/cellar/{item_id}/consume", json={"quantity": 1})
    assert c2.status_code == 200
    assert c2.json()["status"] == "depleted"
    assert c2.json()["remaining_quantity"] == 0
    assert client.get("/api/v1/cellar").json() == []

    rec_biased = isolated.recommend_pairing(
        DishPairingRequest(dish_id="chuleton-brasa", max_budget_eur=60.0)
    )
    assert rec_biased.sensory_bias_applied is True
    plan_biased = isolated.plan_evening_menu(
        EveningMenuRequest(
            occasion="Cena Romántica",
            starter_dish_id="salmorejo-cordobes",
            main_dish_id="chuleton-brasa",
            dessert_dish_id="queso-manchego",
            total_budget_eur=130.0,
        )
    )
    assert plan_biased.sensory_bias_applied is True

    # Missing cellar item -> 404
    assert (
        client.post(
            "/api/v1/cellar/missing-id/consume", json={"quantity": 1}
        ).status_code
        == 404
    )


def test_triad_dinner_bridge_links_and_w53_ui_controls(
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify DrinkingWindowAlert Triad links, safe URL guard, and W53 UI markers."""
    assert sanitize_http_base_url("javascript:alert(1)") == ""
    assert sanitize_http_base_url("http://127.0.0.1:8001/") == "http://127.0.0.1:8001"
    links = build_triad_dinner_links(
        mise_en_place_base_url="http://127.0.0.1:8001",
        larder_ledger_base_url="http://127.0.0.1:8002",
        wine_id="vina-ardanza-reserva",
        wine_type="Red",
    )
    assert links["mise_en_place_url"].startswith("http://127.0.0.1:8001/?")
    assert "vina-ardanza-reserva" in links["larder_ledger_url"]
    assert "/api/v1/triad/zero-waste-match" in links["larder_zero_waste_api_url"]

    isolated = _isolated_engine()
    monkeypatch.setattr(main_module, "sommelier", isolated)
    client.post(
        "/api/v1/cellar",
        json={"wine_id": "vina-ardanza-reserva", "quantity": 1},
    )
    analytics = client.get("/api/v1/cellar/analytics").json()
    assert len(analytics["drinking_window_alerts"]) == 1
    alert = analytics["drinking_window_alerts"][0]
    assert alert["suggested_dish_id"]
    assert alert["suggested_dish_name"]
    assert alert["mise_en_place_url"].startswith("http://127.0.0.1:8001/")
    assert alert["larder_ledger_url"].startswith("http://127.0.0.1:8002/")

    html = client.get("/").text
    for marker in (
        'id="btn-bodega-scan-label"',
        'id="label-scan-input"',
        'id="btn-scan-label-upload"',
        'id="label-scan-confidence-badge"',
        'id="label-scan-matches"',
        'id="new-wine-add-to-cellar"',
        'id="cellar-triad-bridge-panel"',
        'id="btn-triad-open-veladas"',
        'id="triad-link-mise"',
        'id="triad-link-larder"',
    ):
        assert marker in html, f"Missing W53 UI marker {marker}"

    js_res = client.get("/static/js/label-scanner.js")
    assert js_res.status_code == 200
    assert js_res.headers.get("cache-control") == "no-cache"


def test_extracted_label_schema_validation_defaults() -> None:
    """Verify ExtractedLabelData Pydantic v2 validation bounds."""
    item = ExtractedLabelData(name="Test Wine", vintage=2020, confidence=0.5)
    assert item.provider == "stub"
    assert item.vintage == 2020
