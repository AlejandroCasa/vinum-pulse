"""Integration tests for Vinum Pulse FastAPI endpoints."""

from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from app.main import app, sommelier
from app.sommelier import SommelierEngine

client = TestClient(app)


def test_health_check() -> None:
    """Verify /healthz returns 200 OK for Kubernetes probes."""
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_wines_endpoint() -> None:
    """Verify /api/v1/wines returns full wine list with terroir metadata."""
    response = client.get("/api/v1/wines")
    assert response.status_code == 200
    wines = response.json()
    assert isinstance(wines, list)
    assert len(wines) >= 35
    sample = wines[0]
    assert "id" in sample
    assert "name" in sample
    assert "sensory" in sample
    assert "latitude" in sample
    assert "longitude" in sample
    assert "altitude_m" in sample
    assert "soil_type" in sample
    assert "climate" in sample
    assert "tagline" in sample


def test_list_wines_with_query_params() -> None:
    """Verify /api/v1/wines respects query filters."""
    response = client.get(
        "/api/v1/wines",
        params={"appellation": "Rioja", "wine_type": "Red", "max_price": 40.0},
    )
    assert response.status_code == 200
    wines = response.json()
    assert len(wines) >= 1
    for w in wines:
        assert "Rioja" in w["appellation"]
        assert w["wine_type"] == "Red"
        assert w["price_eur"] <= 40.0


def test_list_dishes_endpoint() -> None:
    """Verify /api/v1/dishes returns 50 gastronomic dishes across 10 sections."""
    response = client.get("/api/v1/dishes")
    assert response.status_code == 200
    dishes = response.json()
    assert len(dishes) == 50
    sample = dishes[0]
    assert "id" in sample
    assert "target_sensory" in sample
    assert "body" in sample["target_sensory"]
    categories = {d["category"] for d in dishes}
    assert len(categories) == 10
    assert "Pasta" in categories
    dish_ids = {d["id"] for d in dishes}
    for expected_id in (
        "boeuf-bourguignon",
        "magret-de-canard",
        "ossobuco-alla-milanese",
        "bistecca-alla-fiorentina",
        "beef-wellington",
        "stilton-aged-cheddar",
        "tiramisu-clasico",
        "spaghetti-alla-carbonara",
        "cacio-e-pepe-romano",
        "pappardelle-ragu-cinghiale",
        "spaghetti-alle-vongole",
        "lasagna-alla-bolognese",
        "tagliatelle-al-tartufo",
    ):
        assert expected_id in dish_ids


def test_list_regions_endpoint() -> None:
    """Verify /api/v1/regions returns summaries across all 35 European appellations."""
    response = client.get("/api/v1/regions")
    assert response.status_code == 200
    regions = response.json()
    assert len(regions) == 35
    sample = regions[0]
    assert "appellation" in sample
    assert "country" in sample
    assert "classification" in sample
    assert "wine_count" in sample
    assert "climate_type" in sample


def test_country_query_filters_across_catalog_endpoints() -> None:
    """Verify ?country= filters wines, regions, and atlas GeoJSON accurately."""
    expected_wines = {
        "España": 115,
        "Francia": 55,
        "Italia": 55,
        "Inglaterra": 25,
    }
    expected_regions = {
        "España": 15,
        "Francia": 8,
        "Italia": 8,
        "Inglaterra": 4,
    }

    for country, wine_total in expected_wines.items():
        w_res = client.get("/api/v1/wines", params={"country": country})
        assert w_res.status_code == 200
        wines = w_res.json()
        assert len(wines) == wine_total
        assert all(w["country"] == country for w in wines)

        r_res = client.get("/api/v1/regions", params={"country": country})
        assert r_res.status_code == 200
        regions = r_res.json()
        assert len(regions) == expected_regions[country]
        assert all(r["country"] == country for r in regions)

        g_res = client.get(
            "/api/v1/atlas/geojson", params={"layer": "all", "country": country}
        )
        assert g_res.status_code == 200
        features = g_res.json()["features"]
        assert len(features) == wine_total + expected_regions[country]
        assert all(f["properties"]["country"] == country for f in features)


def test_recommend_pairing_endpoint_success() -> None:
    """Verify POST /api/v1/pairings/recommend returns valid pairing recommendation."""
    payload = {
        "dish_id": "chuleton-brasa",
        "max_budget_eur": 50.0,
        "preferred_type": "Red",
    }
    response = client.post("/api/v1/pairings/recommend", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["dish_name"] == "Chuletón de vaca vieja a la brasa"
    assert data["compatibility_score"] > 80.0
    assert "primary_wine" in data
    assert data["primary_wine"]["price_eur"] <= 50.0
    assert "sommelier_explanation" in data
    assert len(data["sommelier_explanation"]) > 20


def test_recommend_pairing_endpoint_not_found_dish() -> None:
    """Verify 404 response when querying invalid dish ID."""
    payload = {
        "dish_id": "non-existent-paella",
        "max_budget_eur": 50.0,
    }
    response = client.post("/api/v1/pairings/recommend", json=payload)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_recommend_pairing_endpoint_budget_too_low() -> None:
    """Verify 404 response when budget is below any available wine."""
    payload = {
        "dish_id": "chuleton-brasa",
        "max_budget_eur": 2.0,
        "preferred_type": "Red",
    }
    response = client.post("/api/v1/pairings/recommend", json=payload)
    assert response.status_code == 404
    assert "budget" in response.json()["detail"].lower()


def test_dashboard_ui_endpoint() -> None:
    """Verify GET / returns HTML dashboard with UTF-8 encoding."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Vinum Pulse" in response.text


def test_atlas_geojson_endpoint_wineries() -> None:
    """Verify /api/v1/atlas/geojson returns valid GeoJSON for 250 references."""
    response = client.get("/api/v1/atlas/geojson")
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "FeatureCollection"
    features = data["features"]
    assert len(features) == 250

    # Verify all 35 European appellations and 4 countries are represented
    appellations = {f["properties"]["appellation"] for f in features}
    countries = {f["properties"]["country"] for f in features}
    assert len(appellations) == 35
    assert countries == {"España", "Francia", "Italia", "Inglaterra"}
    assert "D.O.Ca. Rioja" in appellations
    assert "D.O. Vinos de Madrid" in appellations
    assert "D.O. Tarragona / Reus" in appellations
    assert "D.O. Ribera del Guadiana" in appellations
    assert "AOC Bordeaux" in appellations
    assert "DOCG Piemonte" in appellations
    assert "PDO Sussex" in appellations

    # Validate GeoJSON schema, coordinates and terroir properties
    for feat in features:
        assert feat["type"] == "Feature"
        assert feat["geometry"]["type"] == "Point"
        coords = feat["geometry"]["coordinates"]
        assert len(coords) == 2
        lon, lat = coords
        assert -10.0 <= lon <= 19.0
        assert 35.0 <= lat <= 53.0
        p = feat["properties"]
        assert p["feature_type"] == "winery"
        assert "winery" in p
        assert "name" in p
        assert "appellation" in p
        assert "country" in p
        assert "classification" in p
        assert "autonomous_community" in p
        assert "climate" in p
        assert "soil" in p
        assert "altitude_m" in p
        assert "signature_grape" in p
        assert "winery_catalog_summary" in p
        assert "sensory" in p


def test_atlas_geojson_endpoint_layers() -> None:
    """Verify /api/v1/atlas/geojson layers param (regions and all)."""
    # Regions layer
    reg_res = client.get("/api/v1/atlas/geojson", params={"layer": "regions"})
    assert reg_res.status_code == 200
    reg_data = reg_res.json()
    assert reg_data["type"] == "FeatureCollection"
    assert len(reg_data["features"]) == 35
    for feat in reg_data["features"]:
        assert feat["properties"]["feature_type"] == "region"
        assert "country" in feat["properties"]
        assert "classification" in feat["properties"]
        assert "wineries" in feat["properties"]
        assert "winery_count" in feat["properties"]

    # All layer
    all_res = client.get("/api/v1/atlas/geojson", params={"layer": "all"})
    assert all_res.status_code == 200
    all_data = all_res.json()
    assert len(all_data["features"]) == 285


def test_dashboard_ui_atlas_integration() -> None:
    """Verify GET / dashboard embeds Leaflet and Atlas cartographic elements."""
    response = client.get("/")
    assert response.status_code == 200
    html, _, js = _fetch_frontend_bundle()
    assert "leaflet.css" in html
    assert "leaflet.js" in html
    assert "Atlas Cartográfico de Terroirs" in html
    assert 'id="atlas-map"' in html
    assert 'id="atlas-svg-fallback"' in html
    assert 'id="terroir-card"' in html
    assert 'id="do-pills-bar"' in html
    assert "/api/v1/atlas/geojson" in js


# --- Personal Cellar Tests ---


def test_cellar_lifecycle_crud() -> None:
    """Verify adding, listing, and deleting bottles from personal cellar."""
    # 1. Add bottle to cellar
    payload = {
        "wine_id": "vina-ardanza-reserva",
        "quantity": 3,
        "purchase_price_eur": 32.5,
        "storage_location": "Armario Climatizado Balda 2",
        "notes": "Compradas en avanzada para descorchar en 2028.",
    }
    create_res = client.post("/api/v1/cellar", json=payload)
    assert create_res.status_code == 200
    item = create_res.json()
    assert item["wine_id"] == "vina-ardanza-reserva"
    assert item["quantity"] == 3
    assert item["purchase_price_eur"] == 32.5
    assert item["wine"] is not None
    assert item["wine"]["name"] == "Viña Ardanza Reserva"
    item_id = item["id"]

    # 2. List cellar
    list_res = client.get("/api/v1/cellar")
    assert list_res.status_code == 200
    items = list_res.json()
    assert any(i["id"] == item_id for i in items)

    # 3. Decrement quantity (remove 1 bottle)
    dec_res = client.delete(f"/api/v1/cellar/{item_id}?quantity=1")
    assert dec_res.status_code == 200
    assert dec_res.json()["remaining"] == 2

    # 4. Remove remaining bottles (delete)
    del_res = client.delete(f"/api/v1/cellar/{item_id}?quantity=2")
    assert del_res.status_code == 200
    assert del_res.json()["remaining"] == 0

    # 5. Delete non-existent item returns 404
    err_res = client.delete(f"/api/v1/cellar/{item_id}")
    assert err_res.status_code == 404


def test_cellar_add_invalid_wine_returns_404() -> None:
    """Verify adding non-existent wine to cellar returns 404 error."""
    payload = {
        "wine_id": "vino-inexistente-123",
        "quantity": 1,
    }
    response = client.post("/api/v1/cellar", json=payload)
    assert response.status_code == 404
    assert "does not exist" in response.json()["detail"]


# --- Evening Menu Planner & W47 UX Tests ---


def test_plan_evening_menu_endpoint_success() -> None:
    """Verify POST /api/v1/pairings/menu-plan returns 3-course sommelier progression."""
    payload = {
        "occasion": "Cena Romántica",
        "starter_dish_id": "salmorejo-cordobes",
        "main_dish_id": "chuleton-brasa",
        "dessert_dish_id": "tarta-queso-idiazabal",
        "total_budget_eur": 120.0,
    }
    response = client.post("/api/v1/pairings/menu-plan", json=payload)
    assert response.status_code == 200
    plan = response.json()
    assert plan["occasion"] == "Cena Romántica"
    assert plan["total_budget_eur"] == 120.0
    assert plan["total_price_eur"] <= 120.0
    assert len(plan["courses"]) == 3
    wine_ids = {c["wine"]["id"] for c in plan["courses"]}
    assert len(wine_ids) == 3
    for course in plan["courses"]:
        assert "fridge_tip" in course
        assert "uncork_tip" in course
        assert course["vintage_semaphore"] in ("green", "amber", "gold")
        assert len(course["vintage_status_label"]) > 5


def test_plan_evening_menu_endpoint_errors() -> None:
    """Verify POST /api/v1/pairings/menu-plan returns 404 on invalid input."""
    bad_dish_payload = {
        "occasion": "Barbacoa con Amigos",
        "starter_dish_id": "plato-inexistente",
        "main_dish_id": "chuleton-brasa",
        "dessert_dish_id": "queso-manchego",
        "total_budget_eur": 100.0,
    }
    res_dish = client.post("/api/v1/pairings/menu-plan", json=bad_dish_payload)
    assert res_dish.status_code == 404
    assert "not found" in res_dish.json()["detail"]

    low_budget_payload = {
        "occasion": "Barbacoa con Amigos",
        "starter_dish_id": "salmorejo-cordobes",
        "main_dish_id": "chuleton-brasa",
        "dessert_dish_id": "queso-manchego",
        "total_budget_eur": 10.0,
    }
    res_budget = client.post("/api/v1/pairings/menu-plan", json=low_budget_payload)
    assert res_budget.status_code == 404
    assert "insufficient" in res_budget.json()["detail"].lower()


def _fetch_frontend_bundle() -> tuple[str, str, str]:
    """Fetch dashboard HTML, combined CSS, and combined ES module JS."""
    html = client.get("/").text
    css = (
        client.get("/static/css/main.css").text
        + "\n"
        + client.get("/static/css/print.css").text
    )
    js_files = (
        "api.js",
        "charts.js",
        "atlas.js",
        "carte.js",
        "veladas.js",
        "bodega.js",
        "wine-catalog-form.js",
        "main.js",
    )
    js = "\n".join(client.get(f"/static/js/{name}").text for name in js_files)
    return html, css, js


def test_dashboard_ui_w47_components() -> None:
    """Verify GET / embeds accordion, bottle SVG, tagline, and evening planner."""
    response = client.get("/")
    assert response.status_code == 200
    html, css, js = _fetch_frontend_bundle()
    assert "/static/css/main.css" in html
    assert "/static/css/print.css" in html
    assert "/static/js/main.js" in html
    assert 'id="active-dish-chip"' in html
    assert 'id="res-tagline"' in html
    assert 'id="btn-toggle-tasting-notes"' in html
    assert 'id="res-bottle-visual"' in html
    assert 'id="res-bottle-svg-container"' in html
    assert 'id="evening-planner-section"' in html
    assert 'id="printable-menu-card"' in html
    assert "@media print" in css
    assert ".print-hide-price" in css
    assert "/api/v1/pairings/menu-plan" in js
    print_start = js.index('document.getElementById("print-courses-list")')
    print_end = js.index(
        "export async function addCurrentMenuTrioToCellar()", print_start
    )
    print_block = js[print_start:print_end]
    assert "price_eur" not in print_block
    assert "€" not in print_block


def test_dashboard_ui_tabbed_workspace_navigation() -> None:
    """Verify GET / renders sticky header KPIs and 4-tab SPA workspace."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.text

    assert 'id="app-header"' in html
    assert 'id="global-kpis"' in html
    assert 'id="kpi-wines-count"' in html
    assert 'id="kpi-regions-count"' in html
    assert 'id="kpi-cellar-pill"' in html

    assert 'id="workspace-tablist"' in html
    assert 'role="tablist"' in html
    for tab_id in ("atlas", "carte", "veladas", "bodega"):
        assert f'id="tab-btn-{tab_id}"' in html
        assert f'aria-controls="panel-{tab_id}"' in html
        assert f'id="panel-{tab_id}"' in html
        assert f'aria-labelledby="tab-btn-{tab_id}"' in html
    assert html.count('role="tab"') >= 4
    assert html.count('role="tabpanel"') == 4


def test_dashboard_ui_deep_linking_and_canvas_lifecycle() -> None:
    """Verify URL hash deep linking, keyboard nav, and map/radar resize lifecycle."""
    response = client.get("/")
    assert response.status_code == 200
    _, _, js = _fetch_frontend_bundle()

    assert 'VALID_TABS = ["atlas", "carte", "veladas", "bodega"]' in js
    assert "export function switchTab(tabId, updateHash = true)" in js
    assert 'window.addEventListener("hashchange"' in js
    assert "resolveTabFromHash" in js
    assert "state.atlasMap.invalidateSize()" in js
    assert "state.radarChart.resize()" in js
    assert "ArrowRight" in js
    assert "ArrowLeft" in js


def test_dashboard_ui_contextual_bridges_and_cellar_workspace() -> None:
    """Verify contextual cross-tab bridges, catalog filters, toast, and cellar UI."""
    html, _, js = _fetch_frontend_bundle()

    # Atlas layer toggles & integrated 5D radar
    assert 'id="atlas-layer-bar"' in html
    assert 'data-layer="wineries"' in html
    assert 'data-layer="regions"' in html
    assert 'data-layer="all"' in html
    assert 'id="atlas-radar-panel"' in html
    assert 'id="atlasRadarChart"' in html

    # Contextual bridges across Atlas, La Carte, Veladas, and Mi Bodega
    assert 'id="btn-atlas-to-carte"' in html
    assert 'id="btn-atlas-to-bodega"' in html
    assert 'id="btn-pairing-add-cellar"' in html
    assert 'id="btn-pairing-plan-velada"' in html
    assert 'id="btn-pairing-view-atlas"' in html
    assert 'id="btn-add-trio-cellar"' in html

    # Searchable, paginated & groupable catalog, progression curve, cellar UI & toast
    assert 'id="catalog-search-input"' in html
    assert 'id="catalog-do-filter"' in html
    assert 'id="catalog-price-filter"' in html
    assert 'id="catalog-group-select"' in html
    assert 'id="catalog-page-size"' in html
    assert 'id="catalog-view-controls"' in html
    assert 'id="catalog-active-chips"' in html
    assert 'id="catalog-group-toolbar"' in html
    assert 'id="catalog-pagination"' in html
    assert 'id="catalog-wines-grid"' in html
    assert "Carta Europea de Referencia" in html
    assert "matchesCatalogPriceBand" in js
    assert "buildPaginationModel" in js
    assert "renderCatalogPaginationBar" in js
    assert 'fetch("/api/v1/wines?limit=500")' in js
    assert 'id="progressionChart"' in html
    assert "formatProgressionCourseLabel" in js
    assert "wrapChartLabel" in js
    assert "autoSkip: false" in js
    assert 'c.wine.name.split(" ").slice(0, 2)' not in js
    assert 'id="cellar-analytics-grid"' in html
    assert 'id="cellar-add-form"' in html
    assert 'id="cellar-inventory-list"' in html
    assert 'id="toast-container"' in html
    assert "showToast(" in js


def test_dashboard_ui_zero_key_opensource_cartography() -> None:
    """Verify GET / uses zero-key OSM/IGN open-source tiles without CartoDB."""
    html, css, js = _fetch_frontend_bundle()

    assert "cartocdn" not in (html + js).lower()
    assert "cartodb" not in (html + js).lower()

    assert "https://tile.openstreetmap.org/{z}/{x}/{y}.png" in js
    assert "https://www.ign.es/wmts/ign-base" in js
    assert "vinum-editorial-tiles" in css
    assert "OpenStreetMap Editorial (Zero-Key Open Source)" in html
    assert 'id="atlas-basemap-bar"' in html
    assert 'id="map-engine-label"' not in html
    assert "Cartografía:" not in html
    assert 'data-basemap="osm-editorial"' in html
    assert 'data-basemap="ign-espana"' in html
    assert 'data-basemap="svg-offline"' in html
    assert "tileerror" in js
    assert "applyLeafletBasemap" in js


def test_dashboard_ui_european_atlas_and_country_filters() -> None:
    """Verify GET / embeds European country selectors, bounds, and SVG vector map."""
    html, _, js = _fetch_frontend_bundle()

    assert 'id="country-pills-bar"' in html
    assert "Todos (Europa)" in html
    for country in ("España", "Francia", "Italia", "Inglaterra"):
        assert f'data-country="{country}"' in html
    assert 'id="catalog-country-filter"' in html
    assert "EUROPE_DEFAULT_VIEW" in js
    assert "COUNTRY_BOUNDS" in js
    assert "fitAtlasToCurrentScope" in js
    assert "flyToBounds" in js
    assert "filterAtlasByCountry" in js
    assert "atlasCountryFilter" not in js
    assert "EUROPE_SVG_POLYGONS" in js
    assert "toggleAtlasSvgVisibility" in js
    assert "Atlas Vectorial Europeo (SVG Offline)" in html


def test_dashboard_ui_dynamic_header_kpis() -> None:
    """Verify GET / renders live DB catalog counts instead of hardcoded 36/12 labels."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.text

    assert "250 Vinos" in html
    assert "35 D.O." in html
    assert "35 Regiones · 250 Bodegas" in html
    assert "Europa (4 Países)" in html
    assert "Todos los países (4)" in html
    assert "Todas las Denominaciones (35)" in html
    assert "36 Vinos" not in html
    assert "12 D.O." not in html
    assert "36 bodegas emblemáticas" not in html


def test_w48_p1_vermouths_pasta_and_flexible_menu_planner_api() -> None:
    """Verify W48 P1 endpoints: 25 Spanish vermouths, Pasta section, and 3-7 courses."""
    # 1. Vermouths filter (25 total, >= 10 from Madrid)
    v_res = client.get("/api/v1/wines", params={"wine_type": "Vermouth"})
    assert v_res.status_code == 200
    vermouths = v_res.json()
    assert len(vermouths) == 25
    assert all(v["country"] == "España" for v in vermouths)
    madrid_vermouths = [
        v for v in vermouths if v["appellation"] == "D.O. Vinos de Madrid"
    ]
    assert len(madrid_vermouths) >= 10

    # 2. Pasta category filter
    p_res = client.get("/api/v1/dishes", params={"category": "Pasta"})
    assert p_res.status_code == 200
    pasta_dishes = p_res.json()
    assert len(pasta_dishes) == 6
    assert all(d["category"] == "Pasta" for d in pasta_dishes)

    # 3. Flexible 5-course and 7-course menu plans
    five_course_payload = {
        "occasion": "Cena Romántica",
        "total_budget_eur": 240.0,
        "courses": [
            {"course_type": "Aperitivo", "dish_id": "gilda-antxoa-piparra"},
            {"course_type": "Entrante", "dish_id": "salmorejo-cordobes"},
            {"course_type": "Pasta / Arroz", "dish_id": "spaghetti-alla-carbonara"},
            {"course_type": "Principal", "dish_id": "chuleton-brasa"},
            {"course_type": "Postre", "dish_id": "tiramisu-clasico"},
        ],
    }
    res5 = client.post("/api/v1/pairings/menu-plan", json=five_course_payload)
    assert res5.status_code == 200
    plan5 = res5.json()
    assert len(plan5["courses"]) == 5
    assert plan5["total_price_eur"] <= 240.0
    assert len({c["wine"]["id"] for c in plan5["courses"]}) == 5
    assert plan5["courses"][2]["course_type"] == "Pasta / Arroz"

    seven_course_payload = {
        "occasion": "Comida Familiar de Domingo",
        "total_budget_eur": 360.0,
        "courses": [
            {"course_type": "Aperitivo", "dish_id": "gilda-antxoa-piparra"},
            {"course_type": "Entrante", "dish_id": "burrata-pugliese"},
            {"course_type": "Pescado / Marisco", "dish_id": "spaghetti-alle-vongole"},
            {"course_type": "Pasta / Arroz", "dish_id": "tagliatelle-al-tartufo"},
            {"course_type": "Principal", "dish_id": "bistecca-alla-fiorentina"},
            {"course_type": "Quesos", "dish_id": "queso-manchego"},
            {"course_type": "Postre", "dish_id": "tarta-queso-idiazabal"},
        ],
    }
    res7 = client.post("/api/v1/pairings/menu-plan", json=seven_course_payload)
    assert res7.status_code == 200
    plan7 = res7.json()
    assert len(plan7["courses"]) == 7
    assert plan7["total_price_eur"] <= 360.0
    assert len({c["wine"]["id"] for c in plan7["courses"]}) == 7

    # 4. Reject >7 or <3 courses with 422
    too_many = {
        "occasion": "Test",
        "total_budget_eur": 400.0,
        "courses": [
            {"course_type": "Entrante", "dish_id": "salmorejo-cordobes"}
            for _ in range(8)
        ],
    }
    assert client.post("/api/v1/pairings/menu-plan", json=too_many).status_code == 422

    # 5. Verify UI embeds Vermut filter, Pasta category, and flexible course builder
    html, _, js = _fetch_frontend_bundle()
    assert 'data-type="Vermouth"' in html
    assert '"Pasta"' in js
    assert 'id="plan-courses-builder"' in html
    assert 'id="btn-add-course"' in html
    assert "PLANNER_COURSE_TYPES" in js


def test_dashboard_ui_dynamic_header_kpis_reflect_catalog_changes(
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify GET / reflects updated catalog stats and in-memory fallback counts."""
    in_memory_engine = SommelierEngine(wines=sommelier.get_wines()[:3])
    wines_n, regions_n, countries_n = in_memory_engine.get_catalog_stats()
    assert wines_n == 3
    assert regions_n >= 1
    assert countries_n >= 1

    monkeypatch.setattr(sommelier, "get_catalog_stats", lambda: (255, 36, 5))
    response = client.get("/")
    assert response.status_code == 200
    html = response.text
    assert "255 Vinos" in html
    assert "36 D.O." in html
    assert "36 Regiones · 255 Bodegas" in html
    assert "Europa (5 Países)" in html


def test_w49_cellar_analytics_endpoint_valuation_and_alerts() -> None:
    """Verify GET /api/v1/cellar/analytics computes valuation, splits, and alerts."""
    user = "w49_analytics_test"
    added_ids: list[tuple[str, int]] = []
    try:
        # Clean any leftover entries for isolated test user
        existing = client.get("/api/v1/cellar", params={"user_id": user}).json()
        for row in existing:
            client.delete(
                f"/api/v1/cellar/{row['id']}",
                params={"user_id": user, "quantity": row["quantity"]},
            )

        items_to_add = [
            {
                "wine_id": "vermut-zarro-reserva",
                "quantity": 2,
                "purchase_price_eur": 12.0,
                "storage_location": "Estante Vermut",
            },
            {
                "wine_id": "castillo-ygay-gran-reserva",
                "quantity": 1,
                "purchase_price_eur": 120.0,
                "storage_location": "Cava Alta",
            },
            {
                "wine_id": "ramon-bilbao-crianza",
                "quantity": 1,
                "purchase_price_eur": 10.0,
                "storage_location": "Balda Diaria",
            },
        ]
        for payload in items_to_add:
            res = client.post("/api/v1/cellar", params={"user_id": user}, json=payload)
            assert res.status_code == 200
            data = res.json()
            added_ids.append((data["id"], data["quantity"]))

        analytics_res = client.get("/api/v1/cellar/analytics", params={"user_id": user})
        assert analytics_res.status_code == 200
        body = analytics_res.json()
        assert body["total_bottles"] == 4
        assert body["unique_labels"] == 3
        assert body["total_acquisition_cost_eur"] == 154.0
        assert body["total_market_value_eur"] > 0.0
        assert "unrealized_gain_eur" in body
        assert "unrealized_gain_pct" in body

        type_names = {entry["name"] for entry in body["diversification_by_type"]}
        assert "Vermouth" in type_names
        assert "Red" in type_names
        assert any(c["name"] == "España" for c in body["diversification_by_country"])
        alerts = body["drinking_window_alerts"]
        assert len(alerts) == 3
        order = {"amber": 0, "gold": 1, "green": 2}
        ranks = [order[a["semaphore"]] for a in alerts]
        assert ranks == sorted(ranks)
        assert alerts[0]["wine_id"] == "ramon-bilbao-crianza"
        assert alerts[0]["semaphore"] == "amber"
    finally:
        for item_id, qty in added_ids:
            client.delete(
                f"/api/v1/cellar/{item_id}",
                params={"user_id": user, "quantity": qty},
            )


def test_w49_pairing_country_preference_and_grouped_veladas_api() -> None:
    """Verify preferred_country pairing filter and grouped-courses menu planner."""
    pair_res = client.post(
        "/api/v1/pairings/recommend",
        json={
            "dish_id": "risotto-funghi-porcini",
            "max_budget_eur": 80.0,
            "preferred_type": "Red",
            "preferred_country": "Italia",
        },
    )
    assert pair_res.status_code == 200
    pair_data = pair_res.json()
    assert pair_data["primary_wine"]["country"] == "Italia"
    assert pair_data["fallback_note"] is None

    grouped_res = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "total_budget_eur": 130.0,
            "courses": [
                {"course_type": "Aperitivo", "dish_id": "gilda-antxoa-piparra"},
                {"course_type": "Entrante", "dish_id": "burrata-pugliese"},
                {"course_type": "Principal", "dish_id": "chuleton-brasa"},
                {"course_type": "Postre", "dish_id": "tarta-queso-idiazabal"},
            ],
            "course_groups": [
                {"group_label": "Aperitivo & Entrante", "course_indices": [0, 1]},
                {"group_label": "Principal", "course_indices": [2]},
                {"group_label": "Postre", "course_indices": [3]},
            ],
        },
    )
    assert grouped_res.status_code == 200
    plan = grouped_res.json()
    assert len(plan["courses"]) == 4
    assert plan["total_bottles"] == 3
    assert len(plan["bottle_groups"]) == 3
    assert plan["courses"][0]["wine"]["id"] == plan["courses"][1]["wine"]["id"]
    assert plan["courses"][0]["shared_with_courses"] == [1, 2]
    assert plan["bottle_groups"][0]["course_numbers"] == [1, 2]


def test_w49_manual_wine_creation_isolated_db(monkeypatch: MonkeyPatch) -> None:
    """Verify POST /api/v1/wines creates, analyzes, and persists wines cleanly."""
    from sqlalchemy.orm import Session, sessionmaker

    import app.main as main_module
    from app.database import create_db_engine
    from app.sommelier import init_db

    db_engine = create_db_engine("sqlite:///:memory:")
    factory = sessionmaker(
        bind=db_engine, autoflush=False, expire_on_commit=False, class_=Session
    )
    init_db(db_engine, factory)
    isolated = SommelierEngine(session_factory=factory)
    monkeypatch.setattr(main_module, "sommelier", isolated)

    # 1. Known winery inherits D.O., country, terroir
    res_ok = client.post(
        "/api/v1/wines",
        json={
            "name": "Viña Ardanza Edición Especial",
            "vintage": 2018,
            "winery": "La Rioja Alta, S.A.",
        },
    )
    assert res_ok.status_code == 201
    created = res_ok.json()
    assert created["appellation"] == "D.O.Ca. Rioja"
    assert created["country"] == "España"
    assert created["wine_type"] == "Red"
    assert created["sensory"]["body"] >= 7.0
    assert len(created["tasting_notes"]) > 15
    assert len(created["tagline"]) > 10

    # Verify persisted and visible in /api/v1/wines and /api/v1/atlas/geojson
    wines_list = client.get("/api/v1/wines", params={"limit": 500}).json()
    assert any(w["id"] == created["id"] for w in wines_list)
    geo = client.get("/api/v1/atlas/geojson").json()
    assert any(f["id"] == created["id"] for f in geo["features"])

    # 2. Unknown winery without appellation or country returns 422
    res_422 = client.post(
        "/api/v1/wines",
        json={
            "name": "Sin Origen Conocido",
            "vintage": 2023,
            "winery": "Bodega Inexistente XYZ",
        },
    )
    assert res_422.status_code == 422

    # 3. Unknown winery with explicit DO metadata succeeds
    res_new_winery = client.post(
        "/api/v1/wines",
        json={
            "name": "Chablis Premier Cru Test",
            "vintage": 2022,
            "winery": "Domaine Test Bourgogne",
            "appellation": "AOC Bourgogne",
        },
    )
    assert res_new_winery.status_code == 201
    assert res_new_winery.json()["country"] == "Francia"


def test_w49_ui_editorial_print_country_modal_and_cellar_features() -> None:
    """Verify W49 UI elements: country pairing selector, print SVG, modal, bodega."""
    html, css, js = _fetch_frontend_bundle()
    assert 'id="country-selector"' in html
    assert "preferred_country" in js
    assert 'id="print-progression-curve-section"' in html
    assert 'id="print-progression-svg-container"' in html
    assert "renderPrintableProgressionSvg" in js
    assert "break-inside: avoid" in css
    assert "break-after: avoid" in css
    assert 'id="add-wine-modal"' in html
    assert 'id="btn-open-add-wine-modal"' in html
    assert "/api/v1/cellar/analytics" in js
    assert 'id="cellar-diversification-panel"' in html
    assert 'id="cellar-alerts-panel"' in html
    assert "btn-toggle-group-prev" in js


def test_w49_ui_print_fit_single_page_controls() -> None:
    """Verify single-page A4 print fit toggle, CSS scaling, and curve option."""
    html, css, js = _fetch_frontend_bundle()
    assert 'id="printable-menu-stage"' in html
    assert 'id="print-controls-bar"' in html
    assert 'id="toggle-print-fit-one-page"' in html
    assert 'id="toggle-print-include-curve"' in html
    assert 'id="print-fit-status-badge"' in html
    assert 'id="dynamic-print-page-style"' in html
    assert "Ajustar a 1 página (A4)" in html
    assert "print-fit-one-page-mode" in css
    assert "--print-fit-scale" in css
    assert "zoom: var(--print-fit-scale, 1) !important;" in css
    assert "overflow: visible !important;" in css
    assert "export function recalculatePrintOnePageScale()" in js
    assert "export function syncPrintLayoutOptions()" in js
    assert "export function printMenuCard()" in js
    assert 'window.addEventListener("beforeprint"' in js


def test_atlas_geojson_wine_type_filter() -> None:
    """Verify /api/v1/atlas/geojson supports wine_type across layers and country."""
    # Wineries layer filtered by Sparkling
    wines_sparkling = client.get(
        "/api/v1/wines", params={"wine_type": "Sparkling"}
    ).json()
    geo_sparkling = client.get(
        "/api/v1/atlas/geojson", params={"layer": "wineries", "wine_type": "Sparkling"}
    )
    assert geo_sparkling.status_code == 200
    features = geo_sparkling.json()["features"]
    assert len(features) == len(wines_sparkling)
    assert len(features) > 0
    assert all(f["properties"]["wine_type"] == "Sparkling" for f in features)

    # Regions layer filtered by Vermouth only includes appellations with Vermouth
    geo_regions = client.get(
        "/api/v1/atlas/geojson", params={"layer": "regions", "wine_type": "Vermouth"}
    )
    assert geo_regions.status_code == 200
    region_features = geo_regions.json()["features"]
    expected_vermouth_dos = {
        w["appellation"]
        for w in client.get("/api/v1/wines", params={"wine_type": "Vermouth"}).json()
    }
    assert {f["properties"]["appellation"] for f in region_features} == (
        expected_vermouth_dos
    )

    # Combined country + wine_type filter on layer=all
    geo_combo = client.get(
        "/api/v1/atlas/geojson",
        params={"layer": "all", "country": "España", "wine_type": "Red"},
    )
    assert geo_combo.status_code == 200
    combo_features = geo_combo.json()["features"]
    winery_feats = [
        f for f in combo_features if f["properties"]["feature_type"] == "winery"
    ]
    region_feats = [
        f for f in combo_features if f["properties"]["feature_type"] == "region"
    ]
    assert len(winery_feats) > 0
    assert len(region_feats) > 0
    assert all(f["properties"]["country"] == "España" for f in combo_features)
    assert all(f["properties"]["wine_type"] == "Red" for f in winery_feats)
    assert {f["properties"]["appellation"] for f in region_feats} == {
        f["properties"]["appellation"] for f in winery_feats
    }


def test_atlas_ui_wine_type_selector_controls() -> None:
    """Verify Atlas & Terroir renders wine type quick-select pill bar and JS wiring."""
    html, _, js = _fetch_frontend_bundle()
    assert 'id="atlas-wine-type-pills-bar"' in html
    assert 'id="atlas-selected-type-label"' in html
    assert "Filtro por Tipo de Vino" in html
    for wine_type in ("Red", "White", "Sparkling", "Rose", "Fortified", "Vermouth"):
        assert f'data-wine-type="{wine_type}"' in html
    assert "export async function filterAtlasByWineType(" in js
    assert 'params.set("wine_type", state.selectedAtlasWineType)' in js


def test_spanish_value_catalog_carabal_and_guadiana_api() -> None:
    """Verify Carabal Rasgo 2019, D.O. Ribera del Guadiana, and Spanish value tier."""
    guadiana_res = client.get(
        "/api/v1/wines", params={"appellation": "D.O. Ribera del Guadiana"}
    )
    assert guadiana_res.status_code == 200
    guadiana_wines = guadiana_res.json()
    assert len(guadiana_wines) == 5

    carabal = next((w for w in guadiana_wines if w["id"] == "carabal-rasgo-2019"), None)
    assert carabal is not None
    assert carabal["name"] == "Carabal Rasgo"
    assert carabal["vintage"] == 2019
    assert carabal["appellation"] == "D.O. Ribera del Guadiana"
    assert carabal["price_eur"] == 7.5
    assert carabal["country"] == "España"

    regions_res = client.get("/api/v1/regions", params={"country": "España"})
    assert regions_res.status_code == 200
    regions = regions_res.json()
    guadiana_reg = next(
        (r for r in regions if r["appellation"] == "D.O. Ribera del Guadiana"), None
    )
    assert guadiana_reg is not None
    assert guadiana_reg["wine_count"] == 5

    spain_res = client.get("/api/v1/wines", params={"country": "España"})
    assert spain_res.status_code == 200
    value_spain = [
        w
        for w in spain_res.json()
        if w["wine_type"] != "Vermouth" and w["price_eur"] <= 18.50
    ]
    assert len(value_spain) >= 25


def test_menu_planner_region_filter_api() -> None:
    """Verify preferred_appellation region filter and capacity/unknown 404 guards."""
    res_ok = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 80.0,
            "preferred_appellation": "D.O. Ribera del Guadiana",
        },
    )
    assert res_ok.status_code == 200
    plan = res_ok.json()
    assert plan["applied_appellation"] == "D.O. Ribera del Guadiana"
    assert len(plan["courses"]) == 3
    wine_ids = {c["wine"]["id"] for c in plan["courses"]}
    assert len(wine_ids) == 3
    assert all(
        c["wine"]["appellation"] == "D.O. Ribera del Guadiana" for c in plan["courses"]
    )

    # 6 ungrouped courses in a 5-wine region -> 404
    res_too_many = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Comida Familiar de Domingo",
            "total_budget_eur": 200.0,
            "preferred_appellation": "D.O. Ribera del Guadiana",
            "courses": [
                {"course_type": "Aperitivo", "dish_id": "gilda-antxoa-piparra"},
                {"course_type": "Entrante", "dish_id": "salmorejo-cordobes"},
                {"course_type": "Pescado / Marisco", "dish_id": "rodaballo-brasa"},
                {"course_type": "Pasta / Arroz", "dish_id": "cacio-e-pepe-romano"},
                {"course_type": "Principal", "dish_id": "chuleton-brasa"},
                {"course_type": "Postre", "dish_id": "queso-manchego"},
            ],
        },
    )
    assert res_too_many.status_code == 404

    # Unknown region -> 404
    res_unknown = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 100.0,
            "preferred_appellation": "D.O. Región Inexistente",
        },
    )
    assert res_unknown.status_code == 404


def test_menu_planner_forced_wine_api() -> None:
    """Verify forced_wine_id, course pinning, region combo, grouping, and errors."""
    # 1. Auto-placement
    res_auto = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Barbacoa con Amigos",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 90.0,
            "forced_wine_id": "carabal-rasgo-2019",
        },
    )
    assert res_auto.status_code == 200
    plan_auto = res_auto.json()
    assert plan_auto["forced_wine_id"] == "carabal-rasgo-2019"
    assert plan_auto["total_price_eur"] <= plan_auto["total_budget_eur"]
    assert any(c["wine"]["id"] == "carabal-rasgo-2019" for c in plan_auto["courses"])
    forced_grp = next(
        (
            g
            for g in plan_auto["bottle_groups"]
            if g["wine"]["id"] == "carabal-rasgo-2019"
        ),
        None,
    )
    assert forced_grp is not None
    assert "[Vino fijado por ti]" in forced_grp["sommelier_note"]

    # 2. Explicit course placement + region filter for remaining bottles
    res_combo = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 120.0,
            "preferred_appellation": "D.O.Ca. Rioja",
            "forced_wine_id": "carabal-rasgo-2019",
            "forced_wine_course_index": 1,
        },
    )
    assert res_combo.status_code == 200
    plan_combo = res_combo.json()
    assert plan_combo["applied_appellation"] == "D.O.Ca. Rioja"
    assert plan_combo["courses"][1]["wine"]["id"] == "carabal-rasgo-2019"
    assert plan_combo["courses"][0]["wine"]["appellation"] == "D.O.Ca. Rioja"
    assert plan_combo["courses"][2]["wine"]["appellation"] == "D.O.Ca. Rioja"

    # 3. Forced wine inside shared bottle group [0, 1]
    res_grouped = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Tardeo & Tapas Gourmet",
            "total_budget_eur": 110.0,
            "courses": [
                {"course_type": "Aperitivo", "dish_id": "gilda-antxoa-piparra"},
                {"course_type": "Entrante", "dish_id": "salmorejo-cordobes"},
                {"course_type": "Principal", "dish_id": "chuleton-brasa"},
                {"course_type": "Postre", "dish_id": "queso-manchego"},
            ],
            "course_groups": [
                {"group_label": "Inicio Compartido", "course_indices": [0, 1]},
                {"group_label": "Principal", "course_indices": [2]},
                {"group_label": "Postre", "course_indices": [3]},
            ],
            "forced_wine_id": "carabal-rasgo-2019",
            "forced_wine_course_index": 1,
        },
    )
    assert res_grouped.status_code == 200
    plan_grouped = res_grouped.json()
    assert plan_grouped["courses"][0]["wine"]["id"] == "carabal-rasgo-2019"
    assert plan_grouped["courses"][1]["wine"]["id"] == "carabal-rasgo-2019"

    # 4. Validation errors (422) & domain errors (404)
    res_422_missing_id = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 100.0,
            "forced_wine_course_index": 1,
        },
    )
    assert res_422_missing_id.status_code == 422

    res_422_oob = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 100.0,
            "forced_wine_id": "carabal-rasgo-2019",
            "forced_wine_course_index": 3,
        },
    )
    assert res_422_oob.status_code == 422

    res_404_unknown = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 100.0,
            "forced_wine_id": "vino-fantasma-inexistente",
        },
    )
    assert res_404_unknown.status_code == 404

    res_404_price = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 100.0,
            "forced_wine_id": "vega-sicilia-unico",
        },
    )
    assert res_404_price.status_code == 404

    res_404_remaining = client.post(
        "/api/v1/pairings/menu-plan",
        json={
            "occasion": "Cena Romántica",
            "starter_dish_id": "salmorejo-cordobes",
            "main_dish_id": "chuleton-brasa",
            "dessert_dish_id": "queso-manchego",
            "total_budget_eur": 8.0,
            "forced_wine_id": "carabal-rasgo-2019",
        },
    )
    assert res_404_remaining.status_code == 404


def test_dashboard_ui_veladas_region_and_forced_wine_controls() -> None:
    """Verify Veladas UI renders region/forced-wine filters and veladas.js wiring."""
    html_res = client.get("/")
    assert html_res.status_code == 200
    html = html_res.text
    for dom_id in (
        "plan-region-filter",
        "plan-forced-wine-select",
        "plan-forced-wine-search",
        "plan-forced-wine-course",
        "plan-error-banner",
        "btn-plan-reset-filters",
    ):
        assert dom_id in html

    js_res = client.get("/static/js/veladas.js")
    assert js_res.status_code == 200
    veladas_js = js_res.text
    for symbol in (
        "preferred_appellation",
        "forced_wine_id",
        "forced_wine_course_index",
        "populatePlannerWineFilters",
        "resetPlannerWineFilters",
    ):
        assert symbol in veladas_js
