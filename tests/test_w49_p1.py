"""Tests for 2026-W49 P1 features: static UI, /metrics, tasting notes, K8s."""

from pathlib import Path

from fastapi.testclient import TestClient
from pytest import MonkeyPatch
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

import app.main as main_module
from app.cellar_export import (
    build_cellar_csv_backup,
    build_cellar_json_backup,
    parse_cellar_csv_backup,
)
from app.database import create_db_engine
from app.metrics import metrics_registry
from app.sommelier import SommelierEngine, init_db

client = TestClient(main_module.app)


def test_modular_frontend_static_assets_and_ui_controls() -> None:
    """Verify modular Jinja2 HTML, CSS, ES modules, and #bodega export/rating UI."""
    root_res = client.get("/")
    assert root_res.status_code == 200
    html = root_res.text
    assert 'id="btn-cellar-export-json"' in html
    assert 'id="btn-cellar-export-csv"' in html
    assert 'id="btn-cellar-import-backup"' in html
    assert 'id="cellar-rating-input"' in html
    assert 'id="cellar-tasting-notes-input"' in html
    assert "/static/js/main.js?v=" in html

    for asset in (
        "/static/css/main.css",
        "/static/css/print.css",
        "/static/js/api.js",
        "/static/js/charts.js",
        "/static/js/atlas.js",
        "/static/js/carte.js",
        "/static/js/veladas.js",
        "/static/js/bodega.js",
        "/static/js/label-scanner.js",
        "/static/js/wine-catalog-form.js",
        "/static/js/main.js",
    ):
        res = client.get(asset)
        assert res.status_code == 200, f"Expected 200 for {asset}"
        assert res.headers.get("cache-control") == "no-cache"
        assert len(res.text) > 50


def test_prometheus_metrics_endpoint_tracks_pairings_plans_and_cellar(
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify GET /metrics exposes Prometheus 0.0.4 counters and gauges."""
    db_engine = create_db_engine("sqlite:///:memory:")
    factory = sessionmaker(
        bind=db_engine, autoflush=False, expire_on_commit=False, class_=Session
    )
    init_db(db_engine, factory)
    isolated = SommelierEngine(session_factory=factory)
    monkeypatch.setattr(main_module, "sommelier", isolated)
    metrics_registry.reset()

    pair_res = client.post(
        "/api/v1/pairings/recommend",
        json={
            "dish_id": "chuleton-brasa",
            "max_budget_eur": 60.0,
            "preferred_type": "Red",
        },
    )
    assert pair_res.status_code == 200

    plan_res = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 120.0,
        },
    )
    assert plan_res.status_code == 200

    wine_res = client.post(
        "/api/v1/wines",
        json={
            "name": "Viña Ardanza Reserva Metrics",
            "vintage": 2019,
            "winery": "La Rioja Alta, S.A.",
        },
    )
    assert wine_res.status_code == 201

    cellar_res = client.post(
        "/api/v1/cellar",
        json={
            "wine_id": "vina-ardanza-reserva",
            "quantity": 2,
            "purchase_price_eur": 30.0,
        },
    )
    assert cellar_res.status_code == 200

    metrics_res = client.get("/metrics")
    assert metrics_res.status_code == 200
    assert "text/plain" in metrics_res.headers["content-type"]
    body = metrics_res.text
    assert "vinum_pulse_catalog_wines_total{" in body
    assert "vinum_pulse_catalog_regions_total 35" in body
    assert "vinum_pulse_wines_created_total 1" in body
    assert "vinum_pulse_pairing_queries_total{" in body
    assert "vinum_pulse_pairing_compatibility_score_count 1" in body
    assert (
        'vinum_pulse_menu_plans_total{courses="3",groups="3",'
        'occasion="Cena Romántica"} 1'
    ) in body
    assert "vinum_pulse_cellar_bottles_total 2" in body
    assert "vinum_pulse_cellar_acquisition_cost_eur 60.00" in body


def test_cellar_tasting_notes_patch_and_json_csv_export_import(
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify 1-5 rating, PATCH updates, CSV/JSON export, and import restore."""
    db_engine = create_db_engine("sqlite:///:memory:")
    factory = sessionmaker(
        bind=db_engine, autoflush=False, expire_on_commit=False, class_=Session
    )
    init_db(db_engine, factory)
    isolated = SommelierEngine(session_factory=factory)
    monkeypatch.setattr(main_module, "sommelier", isolated)

    # 1. Create cellar item with personal rating and tasting notes
    create_res = client.post(
        "/api/v1/cellar",
        json={
            "wine_id": "vina-ardanza-reserva",
            "quantity": 2,
            "purchase_price_eur": 31.0,
            "storage_location": "Balda 1",
            "notes": "=Compra directa bodega",
            "personal_rating": 5,
            "tasting_notes": "Cereza madura, vainilla fina y tanino sedoso.",
        },
    )
    assert create_res.status_code == 200
    created = create_res.json()
    assert created["personal_rating"] == 5
    assert "Cereza madura" in created["tasting_notes"]
    item_id = created["id"]

    # 2. PATCH personal rating & tasting notes
    patch_res = client.patch(
        f"/api/v1/cellar/{item_id}",
        json={
            "personal_rating": 4,
            "tasting_notes": "Evolucionado en copa, acidez vibrante.",
            "storage_location": "Cava Alta",
        },
    )
    assert patch_res.status_code == 200
    patched = patch_res.json()
    assert patched["personal_rating"] == 4
    assert patched["storage_location"] == "Cava Alta"
    assert "acidez vibrante" in patched["tasting_notes"]

    # 3. Export JSON and CSV (check CSV formula-injection neutralization)
    json_export = client.get("/api/v1/cellar/export", params={"format": "json"})
    assert json_export.status_code == 200
    json_body = json_export.json()
    assert json_body["schema"] == "vinum-pulse-cellar-backup-v1"
    assert json_body["total_entries"] == 1
    assert json_body["items"][0]["personal_rating"] == 4

    csv_export = client.get("/api/v1/cellar/export", params={"format": "csv"})
    assert csv_export.status_code == 200
    assert "text/csv" in csv_export.headers["content-type"]
    csv_text = csv_export.text
    assert "'=Compra directa bodega" in csv_text
    assert "vina-ardanza-reserva" in csv_text

    # 4. Restore into a fresh user cellar from CSV and JSON, skipping unknown IDs
    import_csv_res = client.post(
        "/api/v1/cellar/import",
        params={"user_id": "restored_user"},
        json={"raw_csv": csv_text},
    )
    assert import_csv_res.status_code == 200
    restored = import_csv_res.json()
    assert restored["imported"] == 1
    assert restored["skipped"] == 0
    assert restored["items"][0]["personal_rating"] == 4
    assert restored["items"][0]["notes"] == "=Compra directa bodega"

    import_json_res = client.post(
        "/api/v1/cellar/import",
        params={"user_id": "json_user"},
        json={
            "items": [
                {"wine_id": "gramona-imperial", "quantity": 1, "personal_rating": 5},
                {"wine_id": "unknown-ghost-wine", "quantity": 1},
            ]
        },
    )
    assert import_json_res.status_code == 200
    json_summary = import_json_res.json()
    assert json_summary["imported"] == 1
    assert json_summary["skipped"] == 1

    # 5. Error paths (404 missing item, 422 invalid import)
    assert (
        client.patch(
            "/api/v1/cellar/missing-id", json={"personal_rating": 3}
        ).status_code
        == 404
    )
    assert client.post("/api/v1/cellar/import", json={}).status_code == 422
    assert (
        client.post(
            "/api/v1/cellar/import", json={"raw_csv": "invalid_col\nfoo"}
        ).status_code
        == 422
    )


def test_legacy_cellar_sqlite_migration_and_export_helpers() -> None:
    """Verify legacy cellar_items table without tasting columns migrates cleanly."""
    db_engine = create_db_engine("sqlite:///:memory:")
    with db_engine.begin() as conn:
        conn.execute(text("""
                CREATE TABLE cellar_items (
                    id VARCHAR(128) PRIMARY KEY,
                    wine_id VARCHAR(128),
                    user_id VARCHAR(128),
                    quantity INTEGER,
                    purchase_price_eur FLOAT,
                    storage_location VARCHAR(128),
                    notes TEXT
                )
                """))
        conn.execute(text("""
                INSERT INTO cellar_items VALUES (
                    'legacy1', 'vina-ardanza-reserva', 'sommelier',
                    1, 30.0, 'Estante 1', 'Botella legacy'
                )
                """))

    factory = sessionmaker(
        bind=db_engine, autoflush=False, expire_on_commit=False, class_=Session
    )
    init_db(db_engine, factory)
    engine = SommelierEngine(session_factory=factory)
    items = engine.get_cellar()
    assert len(items) == 1
    assert items[0].personal_rating is None
    assert items[0].tasting_notes == ""

    backup = build_cellar_json_backup(items)
    assert backup["total_entries"] == 1
    csv_text = build_cellar_csv_backup(items)
    parsed = parse_cellar_csv_backup(csv_text)
    assert len(parsed) == 1
    assert parsed[0].wine_id == "vina-ardanza-reserva"


def test_k8s_manifests_and_opa_policies_present_and_hardened() -> None:
    """Verify hardened Kubernetes manifests and OPA/Rego security policies."""
    root = Path(__file__).resolve().parent.parent
    deploy = (root / "k8s" / "deployment.yaml").read_text(encoding="utf-8")
    service = (root / "k8s" / "service.yaml").read_text(encoding="utf-8")
    netpol = (root / "k8s" / "networkpolicy.yaml").read_text(encoding="utf-8")
    rego = (root / "policy" / "k8s_security.rego").read_text(encoding="utf-8")

    assert "runAsNonRoot: true" in deploy
    assert "runAsUser: 10001" in deploy
    assert "readOnlyRootFilesystem: true" in deploy
    assert "allowPrivilegeEscalation: false" in deploy
    assert "/healthz" in deploy
    assert "/metrics" in deploy
    assert "ClusterIP" in service
    assert "kind: NetworkPolicy" in netpol
    assert "readOnlyRootFilesystem" in rego
