"""Deterministic enological analyzer and optional AI enrichment for new wines."""

from __future__ import annotations

import json
import os
import re
import unicodedata
from typing import Any

import httpx

from app.catalog.regions import DO_METADATA
from app.schemas import SensoryRadar, WineCreateRequest, WineProfile, WineType

_COUNTRY_CENTROIDS: dict[str, tuple[float, float]] = {
    "españa": (-3.7038, 40.4168),
    "espana": (-3.7038, 40.4168),
    "francia": (2.3522, 46.8566),
    "italia": (11.2558, 43.7696),
    "inglaterra": (-0.3500, 51.0000),
    "portugal": (-7.7500, 41.1500),
    "alemania": (7.1000, 49.9000),
}

_COUNTRY_CLASSIFICATIONS: dict[str, str] = {
    "españa": "D.O.",
    "espana": "D.O.",
    "francia": "AOC",
    "italia": "DOC",
    "inglaterra": "PDO",
    "portugal": "DOC",
    "alemania": "QbA",
}

_BASE_SENSORY_BY_TYPE: dict[WineType, tuple[float, float, float, float, float]] = {
    WineType.RED: (7.4, 6.6, 7.2, 7.6, 6.4),
    WineType.WHITE: (5.2, 8.2, 1.4, 7.8, 2.4),
    WineType.SPARKLING: (4.8, 8.8, 1.2, 7.0, 3.6),
    WineType.ROSE: (4.9, 7.8, 1.8, 8.2, 1.5),
    WineType.FORTIFIED: (6.8, 7.2, 1.8, 6.2, 7.8),
    WineType.VERMOUTH: (6.4, 7.4, 2.0, 8.0, 5.2),
}

_BASE_PRICE_BY_TYPE: dict[WineType, float] = {
    WineType.RED: 24.0,
    WineType.WHITE: 19.0,
    WineType.SPARKLING: 28.0,
    WineType.ROSE: 17.0,
    WineType.FORTIFIED: 22.0,
    WineType.VERMOUTH: 15.0,
}

_WINE_TYPE_KEYWORDS: tuple[tuple[tuple[str, ...], WineType], ...] = (
    (("vermut", "vermouth"), WineType.VERMOUTH),
    (
        ("champagne", "cava", "corpinnat", "prosecco", "brut", "espumoso", "sussex"),
        WineType.SPARKLING,
    ),
    (
        ("jerez", "sherry", "fino", "manzanilla", "oloroso", "amontillado", "px"),
        WineType.FORTIFIED,
    ),
    (("rosado", "rose", "clarete", "provence"), WineType.ROSE),
    (
        (
            "blanco",
            "white",
            "albarino",
            "verdejo",
            "godello",
            "chardonnay",
            "chablis",
            "riesling",
            "sauvignon",
            "rueda",
            "rias baixas",
            "alsace",
            "loire",
            "friuli",
        ),
        WineType.WHITE,
    ),
)

_SENSORY_AGING_RULES: tuple[
    tuple[tuple[str, ...], tuple[float, float, float, float, float]], ...
] = (
    (("gran reserva",), (1.0, 0.0, 0.6, 0.0, 2.0)),
    (("reserva",), (0.6, 0.0, 0.4, 0.0, 1.2)),
    (("crianza", "barrica", "roble"), (0.3, 0.0, 0.0, 0.0, 0.8)),
    (("joven", "robles"), (0.0, 0.0, 0.0, 0.8, -1.8)),
)

_SENSORY_REGION_RULES: tuple[
    tuple[tuple[str, ...], tuple[float, float, float, float, float]], ...
] = (
    (("ribera", "toro", "priorat", "barolo", "bordeaux"), (0.8, 0.0, 0.9, 0.0, 0.0)),
    (("pinot noir", "mencia", "bierzo", "ribeira sacra"), (-0.7, 0.6, -0.8, 0.0, 0.0)),
    (("brut nature", "extra brut", "chablis", "riesling"), (0.0, 0.8, 0.0, 0.0, -1.0)),
)

_SIMPLE_SERVICE_DEFAULTS: dict[WineType, tuple[float, int, str, int]] = {
    WineType.VERMOUTH: (8.0, 0, "Vaso bajo", 4),
    WineType.SPARKLING: (7.0, 0, "Tulipa", 8),
    WineType.FORTIFIED: (10.0, 0, "Copita", 15),
    WineType.ROSE: (9.0, 0, "Tulipa", 3),
}

_TAGLINE_BY_TYPE: dict[WineType, str] = {
    WineType.VERMOUTH: (
        "Aperitivo botánico de {app} con equilibrio cítrico y especiado."
    ),
    WineType.SPARKLING: "Tensión mineral y burbuja cremosa con el sello de {app}.",
    WineType.FORTIFIED: "Complejidad salina y crianza noble característica de {app}.",
    WineType.WHITE: "Frescura atlántica y precisión aromática desde {app}.",
    WineType.ROSE: "Delicadeza frutal y vivacidad gastronómica de {app}.",
}

_TASTING_BY_TYPE: dict[WineType, str] = {
    WineType.VERMOUTH: (
        "Vermut artesanal de {winery} ({app}) con infusión de ajenjo, "
        "piel de cítricos mediterráneos, especias cálidas y amargor equilibrado."
    ),
    WineType.SPARKLING: (
        "Burbuja fina y persistente de {app}. Notas de manzana verde, "
        "brioche tostado y mineralidad sobre suelos de {soil}."
    ),
    WineType.FORTIFIED: (
        "Crianza singular en {app} con aromas de almendra tostada, "
        "salinidad punzante y largo recuerdo seco en paladar."
    ),
    WineType.ROSE: (
        "Rosado gastronómico de {app} con fresa silvestre, pétalos "
        "frescos y final seco y salino."
    ),
}


def _pick[T](value: T | None, fallback: T) -> T:
    """Return explicit value when provided, otherwise fallback."""
    return value if value is not None else fallback


def _pick_str(value: str | None, fallback: str) -> str:
    """Return stripped non-empty string or fallback."""
    if value and value.strip():
        return value.strip()
    return fallback


def _strip_accents(value: str) -> str:
    """Normalize text to ASCII lowercase tokens for slug and keyword matching."""
    decomposed = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def slugify_wine_id(name: str, vintage: int, existing_ids: set[str]) -> str:
    """Generate a unique URL-friendly wine slug from name and vintage."""
    ascii_text = _strip_accents(f"{name}-{vintage}").lower()
    base = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-") or f"wine-{vintage}"
    if base not in existing_ids:
        return base
    suffix = 2
    while f"{base}-{suffix}" in existing_ids:
        suffix += 1
    return f"{base}-{suffix}"


def _clamp_score(value: float) -> float:
    """Clamp sensory dimension score to valid [1.0, 10.0] interval."""
    return round(max(1.0, min(10.0, value)), 1)


def _parse_altitude_midpoint(raw_range: str) -> int:
    """Extract numeric midpoint altitude from metadata strings like '450 - 700 m'."""
    nums = [int(tok) for tok in re.findall(r"\d+", raw_range)]
    if not nums:
        return 500
    return int((nums[0] + nums[-1]) / 2)


def _find_do_metadata(appellation: str | None) -> dict[str, Any] | None:
    """Resolve DO_METADATA entry by exact or partial case-insensitive match."""
    if not appellation or not appellation.strip():
        return None
    needle = _strip_accents(appellation).lower().strip()
    for do_name, meta in DO_METADATA.items():
        if _strip_accents(do_name).lower() == needle:
            return meta
    for do_name, meta in DO_METADATA.items():
        hay = _strip_accents(do_name).lower()
        if needle in hay or hay in needle:
            return meta
    return None


def _find_existing_winery_reference(
    winery: str, existing_wines: list[WineProfile]
) -> WineProfile | None:
    """Return an existing WineProfile from the same winery (case-insensitive)."""
    target = _strip_accents(winery).lower().strip()
    for wine in existing_wines:
        if _strip_accents(wine.winery).lower().strip() == target:
            return wine
    return None


def _terroir_from_existing_winery(
    payload: WineCreateRequest, ref_wine: WineProfile
) -> dict[str, Any]:
    """Inherit appellation, country, coordinates, and terroir from known winery."""
    return {
        "appellation": _pick_str(payload.appellation, ref_wine.appellation),
        "country": _pick_str(payload.country, ref_wine.country),
        "classification": _pick_str(payload.classification, ref_wine.classification),
        "latitude": _pick(payload.latitude, ref_wine.latitude),
        "longitude": _pick(payload.longitude, ref_wine.longitude),
        "altitude_m": _pick(payload.altitude_m, ref_wine.altitude_m),
        "soil_type": _pick_str(payload.soil_type, ref_wine.soil_type),
        "climate": _pick_str(payload.climate, ref_wine.climate),
    }


def _terroir_from_do_metadata(
    payload: WineCreateRequest, do_meta: dict[str, Any]
) -> dict[str, Any]:
    """Build terroir metadata from a matched DO_METADATA entry."""
    center = list(do_meta.get("center", [-3.7038, 40.4168]))
    default_alt = _parse_altitude_midpoint(str(do_meta.get("altitude_range_m", "")))
    return {
        "appellation": str(do_meta["appellation"]),
        "country": _pick_str(payload.country, str(do_meta["country"])),
        "classification": _pick_str(
            payload.classification, str(do_meta["classification"])
        ),
        "latitude": _pick(payload.latitude, float(center[1])),
        "longitude": _pick(payload.longitude, float(center[0])),
        "altitude_m": _pick(payload.altitude_m, default_alt),
        "soil_type": _pick_str(payload.soil_type, str(do_meta["soil"])),
        "climate": _pick_str(payload.climate, str(do_meta["climate"])),
    }


def _terroir_from_country_defaults(payload: WineCreateRequest) -> dict[str, Any]:
    """Build terroir metadata using country centroids for non-DO regions."""
    country = _pick_str(payload.country, "España")
    country_key = _strip_accents(country).lower()
    lon, lat = _COUNTRY_CENTROIDS.get(country_key, (-3.7038, 40.4168))
    default_cls = _COUNTRY_CLASSIFICATIONS.get(country_key, "D.O.")
    return {
        "appellation": _pick_str(payload.appellation, f"Vino de {country}"),
        "country": country,
        "classification": _pick_str(payload.classification, default_cls),
        "latitude": _pick(payload.latitude, lat),
        "longitude": _pick(payload.longitude, lon),
        "altitude_m": _pick(payload.altitude_m, 450),
        "soil_type": _pick_str(payload.soil_type, "Calizo-arcilloso"),
        "climate": _pick_str(payload.climate, "Mediterráneo continental"),
    }


def _resolve_terroir_metadata(
    payload: WineCreateRequest,
    existing_wines: list[WineProfile],
) -> dict[str, Any]:
    """Resolve appellation, country, coordinates, and terroir metadata."""
    ref_wine = _find_existing_winery_reference(payload.winery, existing_wines)
    if ref_wine is not None:
        return _terroir_from_existing_winery(payload, ref_wine)

    if not payload.appellation and not payload.country:
        raise ValueError(
            "Unknown winery: provide 'appellation' or 'country' metadata to register "
            f"a wine from '{payload.winery}'."
        )

    do_meta = _find_do_metadata(payload.appellation)
    if do_meta is not None:
        return _terroir_from_do_metadata(payload, do_meta)
    return _terroir_from_country_defaults(payload)


def infer_wine_type(
    name: str, appellation: str, explicit_type: WineType | None = None
) -> WineType:
    """Deterministically infer WineType from label and appellation cues."""
    if explicit_type is not None:
        return explicit_type
    text = _strip_accents(f"{name} {appellation}").lower()
    for keywords, wtype in _WINE_TYPE_KEYWORDS:
        if any(kw in text for kw in keywords):
            return wtype
    return WineType.RED


def _apply_first_rule_delta(
    text: str,
    rules: tuple[tuple[tuple[str, ...], tuple[float, float, float, float, float]], ...],
    vector: list[float],
) -> None:
    """Apply the first matching keyword rule delta vector in-place."""
    for keywords, deltas in rules:
        if any(k in text for k in keywords):
            for idx, delta in enumerate(deltas):
                vector[idx] += delta
            return


def infer_sensory_profile(
    wine_type: WineType, name: str, appellation: str, vintage: int
) -> SensoryRadar:
    """Compute a deterministic 5D SensoryRadar profile from style and aging cues."""
    vector = list(_BASE_SENSORY_BY_TYPE[wine_type])
    text = _strip_accents(f"{name} {appellation}").lower()

    _apply_first_rule_delta(text, _SENSORY_AGING_RULES, vector)
    for keywords, deltas in _SENSORY_REGION_RULES:
        if any(k in text for k in keywords):
            for idx, delta in enumerate(deltas):
                vector[idx] += delta

    if max(0, 2026 - vintage) >= 8 and wine_type == WineType.RED:
        vector[2] -= 0.3
        vector[4] += 0.4

    return SensoryRadar(
        body=_clamp_score(vector[0]),
        acidity=_clamp_score(vector[1]),
        tannins=_clamp_score(vector[2]),
        fruit=_clamp_score(vector[3]),
        oak=_clamp_score(vector[4]),
    )


def _infer_red_service_params(
    sensory: SensoryRadar, text: str
) -> tuple[float, int, str, int]:
    """Resolve service temperature, decanting, glassware, and aging for reds."""
    is_burgundy = any(
        k in text for k in ("borgo", "pinot", "bierzo", "priorat", "piemonte", "barolo")
    )
    glass = "Borgoña" if is_burgundy else "Burdeos"
    decant = 45 if "gran reserva" in text or sensory.tannins >= 8.0 else 20
    if "joven" in text:
        decant = 0
    aging = 18 if "gran reserva" in text else (12 if "reserva" in text else 7)
    return 16.5, decant, glass, aging


def infer_service_parameters(
    wine_type: WineType, sensory: SensoryRadar, name: str, appellation: str
) -> tuple[float, int, str, int]:
    """Compute (serving_temp_c, decant_minutes, glass_type, aging_potential_years)."""
    simple = _SIMPLE_SERVICE_DEFAULTS.get(wine_type)
    if simple is not None:
        return simple
    if wine_type == WineType.WHITE:
        oaked = sensory.oak >= 5.0
        return (
            11.0 if oaked else 9.0,
            0,
            "Borgoña" if sensory.oak >= 5.5 else "Tulipa",
            8 if oaked else 4,
        )
    text = _strip_accents(f"{name} {appellation}").lower()
    return _infer_red_service_params(sensory, text)


def estimate_price_eur(
    wine_type: WineType, name: str, classification: str, vintage: int
) -> float:
    """Deterministically estimate market price in EUR when omitted."""
    base = _BASE_PRICE_BY_TYPE[wine_type]
    text = _strip_accents(name).lower()
    for keywords, bonus in (
        (("gran reserva", "grand cru"), 32.0),
        (("reserva", "premier cru"), 14.0),
        (("crianza",), 4.0),
    ):
        if any(k in text for k in keywords):
            base += bonus
            break
    if classification in ("D.O.Ca.", "D.O.Q.", "DOCG"):
        base += 5.0
    age_premium = min(18.0, max(0, 2024 - vintage) * 1.5)
    return round(base + age_premium, 2)


def generate_tasting_notes(
    name: str,
    winery: str,
    appellation: str,
    wine_type: WineType,
    sensory: SensoryRadar,
    soil_type: str,
) -> str:
    """Compose crisp Spanish enological tasting notes tailored to profile."""
    template = _TASTING_BY_TYPE.get(wine_type)
    if template is not None:
        return template.format(
            name=name,
            winery=winery,
            app=appellation,
            soil=soil_type.lower(),
        )
    if wine_type == WineType.WHITE:
        oak_note = (
            "matices cremosos de lías y roble sutil"
            if sensory.oak >= 4.5
            else "frescura cítrica y fruta blanca vibrante"
        )
        return (
            f"Blanco expresivo de {winery} ({appellation}) sobre {soil_type.lower()}, "
            f"con {oak_note} y acidez incisiva."
        )
    tannin_desc = (
        "tanino estructurado y profundo"
        if sensory.tannins >= 7.5
        else "tanino sedoso y amable"
    )
    oak_desc = (
        "crianza en roble con notas de cedro, cacao y especias"
        if sensory.oak >= 6.0
        else "fruta negra y roja en primer plano"
    )
    return (
        f"Tinto de {winery} en {appellation} ({soil_type.lower()}): {oak_desc}, "
        f"{tannin_desc} y persistencia armónica en boca."
    )


def generate_tagline(
    appellation: str, wine_type: WineType, sensory: SensoryRadar
) -> str:
    """Generate a single-sentence consumer-facing sensory hook."""
    template = _TAGLINE_BY_TYPE.get(wine_type)
    if template is not None:
        return template.format(app=appellation)
    if sensory.body >= 8.0:
        return f"Profundidad mineral y estructura de guarda en {appellation}."
    return f"Fruta nítida, equilibrio y elegancia cotidiana de {appellation}."


def _maybe_enrich_with_llm(
    wine: WineProfile, payload: WineCreateRequest
) -> WineProfile:
    """Optionally enrich tasting notes and tagline if VINUM_AI_API_KEY is configured."""
    api_key = os.environ.get("VINUM_AI_API_KEY", "").strip()
    endpoint = os.environ.get(
        "VINUM_AI_API_URL", "https://api.openai.com/v1/chat/completions"
    ).strip()
    if not api_key or not endpoint.startswith("https://"):
        return wine
    try:
        prompt = (
            f"Vino: {wine.name} ({wine.vintage}), bodega {wine.winery}, "
            f"{wine.appellation}. Devuelve JSON con claves 'tagline' y 'tasting_notes' "
            "en español profesional."
        )
        res = httpx.post(
            endpoint,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": os.environ.get("VINUM_AI_MODEL", "gpt-4o-mini"),
                "messages": [{"role": "user", "content": prompt}],
                "response_format": {"type": "json_object"},
                "temperature": 0.3,
            },
            timeout=3.0,
        )
        if res.status_code != 200:
            return wine
        parsed: dict[str, Any] = json.loads(
            res.json()["choices"][0]["message"]["content"]
        )
        updates: dict[str, str] = {}
        for field_name, explicit in (
            ("tasting_notes", payload.tasting_notes),
            ("tagline", payload.tagline),
        ):
            val = parsed.get(field_name)
            if not explicit and isinstance(val, str) and val.strip():
                updates[field_name] = val.strip()
        return wine.model_copy(update=updates) if updates else wine
    except (httpx.HTTPError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return wine


def analyze_new_wine(
    payload: WineCreateRequest,
    existing_wines: list[WineProfile],
) -> WineProfile:
    """Build a fully analyzed WineProfile from minimal manual wine entry input."""
    terroir = _resolve_terroir_metadata(payload, existing_wines)
    appellation = str(terroir["appellation"])
    country = str(terroir["country"])
    classification = str(terroir["classification"])

    wine_type = infer_wine_type(payload.name, appellation, payload.wine_type)
    sensory = infer_sensory_profile(
        wine_type=wine_type,
        name=payload.name,
        appellation=appellation,
        vintage=payload.vintage,
    )
    temp_c, decant_min, glass_type, aging_years = infer_service_parameters(
        wine_type=wine_type,
        sensory=sensory,
        name=payload.name,
        appellation=appellation,
    )
    price_eur = (
        round(payload.price_eur, 2)
        if payload.price_eur is not None
        else estimate_price_eur(
            wine_type, payload.name, classification, payload.vintage
        )
    )
    tasting_notes = _pick_str(
        payload.tasting_notes,
        generate_tasting_notes(
            name=payload.name.strip(),
            winery=payload.winery.strip(),
            appellation=appellation,
            wine_type=wine_type,
            sensory=sensory,
            soil_type=str(terroir["soil_type"]),
        ),
    )
    tagline = _pick_str(
        payload.tagline, generate_tagline(appellation, wine_type, sensory)
    )
    wine_id = slugify_wine_id(
        payload.name, payload.vintage, {w.id for w in existing_wines}
    )

    profile = WineProfile(
        id=wine_id,
        name=payload.name.strip(),
        winery=payload.winery.strip(),
        appellation=appellation,
        country=country,
        classification=classification,
        wine_type=wine_type,
        vintage=payload.vintage,
        price_eur=price_eur,
        serving_temp_c=temp_c,
        decant_minutes=decant_min,
        glass_type=glass_type,
        sensory=sensory,
        tasting_notes=tasting_notes,
        latitude=float(terroir["latitude"]),
        longitude=float(terroir["longitude"]),
        altitude_m=int(terroir["altitude_m"]),
        soil_type=str(terroir["soil_type"]),
        climate=str(terroir["climate"]),
        aging_potential_years=aging_years,
        tagline=tagline,
    )
    return _maybe_enrich_with_llm(profile, payload)
