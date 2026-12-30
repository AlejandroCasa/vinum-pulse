"""Homelab Triad contract, schema parity, v1.0.0, and VEX regression tests."""

from __future__ import annotations

import io
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pytest import MonkeyPatch
from sqlalchemy.orm import Session, sessionmaker

import app as app_pkg
import app.main as main_module
from app.database import Settings, create_db_engine
from app.gastronomy_bridge import (
    _FETCH_INGREDIENTS_PG_SQL,
    _FETCH_RECIPES_PG_SQL,
    _UPSERT_DISH_SQL,
    _UPSERT_WINE_SQL,
)
from app.label_scanner import StubVisionLabelProvider, validate_ollama_base_url
from app.schemas import WineType
from app.sommelier import SommelierEngine, init_db

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = REPO_ROOT.parent
HOMELAB_DIR = WORKSPACE_ROOT / "mise-en-place-md" / "deploy" / "homelab"
PG_SCHEMA_SQL = (
    WORKSPACE_ROOT / "mise-en-place-md" / "db" / "init" / "01_gastronomy_schema.sql"
)

client = TestClient(main_module.app)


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


def _extract_pg_table_columns(sql_text: str, table_name: str) -> set[str]:
    """Extract column names from a CREATE TABLE statement in init SQL."""
    pattern = rf"CREATE TABLE IF NOT EXISTS {re.escape(table_name)}\s*\((.*?)\n\);"
    match = re.search(pattern, sql_text, flags=re.DOTALL)
    assert match is not None, f"Missing CREATE TABLE for {table_name}"
    columns: set[str] = set()
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip().rstrip(",")
        if not line or line.startswith("--"):
            continue
        first_token = line.split()[0].upper()
        if first_token in {"PRIMARY", "UNIQUE", "CHECK", "FOREIGN", "CONSTRAINT"}:
            continue
        columns.add(line.split()[0].lower())
    return columns


def _extract_insert_columns(stmt_text: str, table_name: str) -> set[str]:
    """Extract target column names from an INSERT INTO statement."""
    pattern = rf"INSERT INTO {re.escape(table_name)}\s*\((.*?)\)\s*VALUES"
    match = re.search(pattern, stmt_text, flags=re.DOTALL)
    assert match is not None, f"Missing INSERT target columns for {table_name}"
    return {col.strip().lower() for col in match.group(1).split(",") if col.strip()}


def test_v1_ga_version_alignment_and_healthz_contract() -> None:
    """Verify aligned v1.0.0 version metadata and Docker/K8s healthz contract."""
    assert app_pkg.__version__ == "1.0.0"
    assert main_module.app.version == "1.0.0"
    schema = main_module.app.openapi()
    assert schema["info"]["version"] == "1.0.0"

    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}

    dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "mkdir -p /data" in dockerfile
    assert "chown appuser:appgroup /data" in dockerfile
    assert "USER appuser" in dockerfile
    assert "10001" in dockerfile
    assert "HEALTHCHECK" in dockerfile
    assert "/healthz" in dockerfile


def test_larder_ledger_and_mise_http_contracts_stacked(
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify Larder-Ledger cellar JSON, Veladas forced wine, and W53 P0 flow."""
    isolated = _isolated_engine()
    monkeypatch.setattr(main_module, "sommelier", isolated)
    prev_provider = getattr(main_module.app.state, "vision_provider", None)
    main_module.app.state.vision_provider = StubVisionLabelProvider()
    try:
        # 1. Verify stacked Veladas catalog & regional forced-wine planning
        carabal_res = client.get("/api/v1/wines", params={"q": "Carabal"})
        assert carabal_res.status_code == 200
        carabal_wines = carabal_res.json()
        assert any(w["name"] == "Carabal Rasgo" for w in carabal_wines)
        carabal_id = next(
            w["id"] for w in carabal_wines if w["name"] == "Carabal Rasgo"
        )

        plan_res = client.post(
            "/api/v1/pairings/menu-plan",
            json={
                "occasion": "Cena Romántica",
                "starter_dish_id": "salmorejo-cordobes",
                "main_dish_id": "chuleton-brasa",
                "dessert_dish_id": "queso-manchego",
                "total_budget_eur": 120.0,
                "forced_wine_id": carabal_id,
                "forced_wine_course_index": 1,
            },
        )
        assert plan_res.status_code == 200
        plan = plan_res.json()
        assert plan["courses"][1]["wine"]["id"] == carabal_id

        # 2. Verify W53 label scan HITL matches catalog
        buf = io.BytesIO()
        Image.new("RGB", (32, 32), color=(107, 29, 40)).save(buf, format="JPEG")
        scan_res = client.post(
            "/api/v1/wines/scan-label",
            files={"file": ("carabal.jpg", buf.getvalue(), "image/jpeg")},
        )
        assert scan_res.status_code == 200
        assert any(
            m["wine_id"] == carabal_id for m in scan_res.json()["catalog_matches"]
        )

        # 3. Verify Larder-Ledger GET /api/v1/cellar projection contract
        add_res = client.post(
            "/api/v1/cellar",
            params={"user_id": "sommelier"},
            json={
                "wine_id": carabal_id,
                "quantity": 2,
                "storage_location": "Estante A",
            },
        )
        assert add_res.status_code == 200
        item_id = add_res.json()["id"]

        cellar_res = client.get("/api/v1/cellar", params={"user_id": "sommelier"})
        assert cellar_res.status_code == 200
        cellar_list = cellar_res.json()
        assert isinstance(cellar_list, list)
        assert len(cellar_list) == 1
        entry = cellar_list[0]
        assert entry["id"] == item_id
        assert entry["wine_id"] == carabal_id
        assert entry["quantity"] == 2
        assert entry["storage_location"] == "Estante A"
        wine_obj = entry["wine"]
        assert isinstance(wine_obj, dict)
        for key in ("name", "winery", "appellation", "wine_type", "vintage"):
            assert wine_obj.get(key)
        assert isinstance(wine_obj["vintage"], int)

        # 4. Depleting bottles removes them from Larder-Ledger zero-waste pool
        consume_res = client.post(
            f"/api/v1/cellar/{item_id}/consume",
            params={"user_id": "sommelier"},
            json={"quantity": 2, "personal_rating": 5},
        )
        assert consume_res.status_code == 200
        assert consume_res.json()["status"] == "depleted"
        assert (
            client.get("/api/v1/cellar", params={"user_id": "sommelier"}).json() == []
        )
    finally:
        main_module.app.state.vision_provider = prev_provider


def test_homelab_settings_and_ollama_docker_gateway_allowlist() -> None:
    """Verify Compose env vars bind cleanly to Settings and Docker gateway SSRF."""
    cfg = Settings(
        db_path="/data/vinum_pulse.db",
        gastronomy_pg_url="postgresql+psycopg://gastronomy:secret@postgres:5432/gastronomy",
        mise_en_place_base_url="http://mise.localhost:8080",
        larder_ledger_base_url="http://larder.localhost:8080",
        vision_provider="ollama",
        ollama_base_url="http://host.docker.internal:11434",
        ollama_vision_model="qwen2.5vl:7b",
        ollama_allowed_hosts="host.docker.internal",
        rate_limit_enabled=True,
    )
    assert cfg.effective_database_url == "sqlite:////data/vinum_pulse.db"
    with pytest.raises(ValueError):
        validate_ollama_base_url(cfg.ollama_base_url)
    with pytest.raises(ValueError):
        validate_ollama_base_url(
            "http://metadata.google.internal",
            allowed_hosts=frozenset({"metadata.google.internal"}),
        )
    assert (
        validate_ollama_base_url(
            cfg.ollama_base_url,
            allowed_hosts=frozenset({"host.docker.internal"}),
        )
        == "http://host.docker.internal:11434"
    )


def test_cve_2026_137940_imagemath_tiff_unreachable_guard() -> None:
    """Confirm ImageMath is unused and TIFF magic bytes are rejected with HTTP 415."""
    scanner_src = (REPO_ROOT / "app" / "label_scanner.py").read_text(encoding="utf-8")
    assert "ImageMath" not in scanner_src

    for name, payload in (
        ("crafted_le.tiff", b"II*\x00\x08\x00\x00\x00" + b"\x00" * 32),
        ("crafted_be.tiff", b"MM\x00*\x00\x00\x00\x08" + b"\x00" * 32),
    ):
        res = client.post(
            "/api/v1/wines/scan-label",
            files={"file": (name, payload, "image/tiff")},
        )
        assert res.status_code == 415


@pytest.mark.skipif(
    not PG_SCHEMA_SQL.exists(),
    reason="Sibling mise-en-place-md schema SQL not present in standalone checkout.",
)
def test_shared_postgres_schema_matches_gastronomy_bridge_sql() -> None:
    """Verify enology/culinary/pairing PG16 DDL columns match bridge SQL."""
    sql_text = PG_SCHEMA_SQL.read_text(encoding="utf-8")

    pg_wine_cols = _extract_pg_table_columns(sql_text, "enology.wines")
    bridge_wine_cols = _extract_insert_columns(_UPSERT_WINE_SQL.text, "enology.wines")
    assert bridge_wine_cols.issubset(pg_wine_cols)

    pg_dish_cols = _extract_pg_table_columns(sql_text, "enology.dishes")
    bridge_dish_cols = _extract_insert_columns(_UPSERT_DISH_SQL.text, "enology.dishes")
    assert bridge_dish_cols.issubset(pg_dish_cols)

    for wine_type in WineType:
        assert f"'{wine_type.value}'" in sql_text

    recipe_sql = _FETCH_RECIPES_PG_SQL.text.lower()
    for col in (
        "r.id",
        "r.slug",
        "r.title",
        "r.is_subrecipe",
        "rsp.dominant_wine_type",
    ):
        assert col in recipe_sql
    assert "culinary.recipes" in sql_text
    assert "pairing.recipe_sensory_profiles" in sql_text
    assert "pairing.v_dish_with_recipe" in sql_text
    assert "recipe_id" in _FETCH_INGREDIENTS_PG_SQL.text.lower()
    assert "culinary.recipe_ingredients" in sql_text


@pytest.mark.skipif(
    not (HOMELAB_DIR / "docker-compose.yml").exists(),
    reason="Sibling mise-en-place-md homelab compose not present.",
)
def test_homelab_compose_vinum_service_contract() -> None:
    """Verify Vinum Pulse block in unified Homelab Triad Compose matches runtime."""
    compose = (HOMELAB_DIR / "docker-compose.yml").read_text(encoding="utf-8")
    assert "vinum-pulse:" in compose
    assert "dockerfile: Dockerfile" in compose
    assert "http://127.0.0.1:8000/healthz" in compose
    assert "no-new-privileges:true" in compose
    assert "VINUM_DB_PATH:" in compose
    assert "VINUM_GASTRONOMY_PG_URL:" in compose
    assert "VINUM_MISE_EN_PLACE_BASE_URL:" in compose
    assert "VINUM_RATE_LIMIT_ENABLED:" in compose
    assert (
        "LARDER_VINUM_BASE_URL: ${LARDER_VINUM_BASE_URL:-http://vinum-pulse:8000}"
        in compose
    )
