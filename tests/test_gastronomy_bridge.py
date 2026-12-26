"""Unit and SQLite integration tests for Vinum Pulse <-> Mise en Place bridge."""

from __future__ import annotations

from pathlib import Path

from pytest import MonkeyPatch
from sqlalchemy import text

from app.catalog import CURATED_DISHES, CURATED_WINES
from app.database import Settings, create_db_engine
from app.gastronomy_bridge import (
    CANONICAL_DISH_CATEGORIES,
    CulinaryRecipeRecord,
    GastronomyPostgresBridge,
    build_recipe_url,
    infer_recipe_sensory_and_type,
    is_excluded_subrecipe,
    translate_recipe_category,
)
from app.schemas import DishPairingRequest, WineType
from app.sommelier import SommelierEngine


class _StubBridge(GastronomyPostgresBridge):
    """In-memory stub returning deterministic dish-to-recipe links."""

    def __init__(self, links: dict[str, str], base_url: str) -> None:
        super().__init__(pg_url=None, mise_en_place_base_url=base_url)
        self._links = links

    @property
    def enabled(self) -> bool:
        return True

    def fetch_dish_recipe_links(self) -> dict[str, str]:
        return dict(self._links)


def test_build_recipe_url() -> None:
    """Deep-link URL composes cleanly without double slashes."""
    assert (
        build_recipe_url("http://127.0.0.1:8001/", "arroz-meloso-carrillera-setas")
        == "http://127.0.0.1:8001/recipes/arroz-meloso-carrillera-setas"
    )
    assert build_recipe_url("http://127.0.0.1:8001", None) is None


def test_disabled_bridge_is_noop() -> None:
    """Unconfigured bridge does not fail and returns empty link/recipe maps."""
    bridge = GastronomyPostgresBridge(
        pg_url=None,
        mise_en_place_base_url="http://127.0.0.1:8001",
    )
    assert bridge.enabled is False
    assert bridge.sync_catalog(CURATED_WINES[:1], CURATED_DISHES[:1]) == 0
    assert bridge.fetch_dish_recipe_links() == {}
    assert bridge.fetch_culinary_recipes() == []
    assert bridge.fetch_synced_dishes() == []
    assert bridge.sync_recipes_as_dishes() == []


def test_sommelier_attaches_recipe_links_to_dishes_and_recommendations() -> None:
    """Dishes and pairing recommendations include Mise en Place MD deep links."""
    sample_dish = CURATED_DISHES[0]
    bridge = _StubBridge(
        links={sample_dish.id: "arroz-meloso-carrillera-setas"},
        base_url="http://127.0.0.1:8001",
    )
    engine = SommelierEngine(
        wines=CURATED_WINES,
        dishes=CURATED_DISHES,
        gastronomy_bridge=bridge,
    )

    fetched = engine.get_dish_by_id(sample_dish.id)
    assert fetched is not None
    assert fetched.recipe_slug == "arroz-meloso-carrillera-setas"
    assert (
        fetched.recipe_url
        == "http://127.0.0.1:8001/recipes/arroz-meloso-carrillera-setas"
    )

    dishes = engine.get_dishes(limit=100)
    matched = [d for d in dishes if d.id == sample_dish.id]
    assert len(matched) == 1
    assert matched[0].recipe_slug == "arroz-meloso-carrillera-setas"

    rec = engine.recommend_pairing(
        DishPairingRequest(dish_id=sample_dish.id, max_budget_eur=80.0)
    )
    assert rec.dish_recipe_slug == "arroz-meloso-carrillera-setas"
    assert (
        rec.dish_recipe_url
        == "http://127.0.0.1:8001/recipes/arroz-meloso-carrillera-setas"
    )


def test_acl_category_translation_and_subrecipe_exclusion() -> None:
    """Anti-Corruption Layer translates all recipe styles and excludes sub-recipes."""
    assert (
        translate_recipe_category(
            "Principal", "Risotto de boletus", ("setas",), ("arroz carnaroli",)
        )
        == "Arroces"
    )
    assert (
        translate_recipe_category(
            "Italianos", "Tagliatelle al ragú", (), ("pasta fresca",)
        )
        == "Pasta"
    )
    assert (
        translate_recipe_category(
            "Dulces", "Tarta de queso vasca", ("postre",), ("queso crema",)
        )
        == "Postres y Dulces"
    )
    assert (
        translate_recipe_category("Mar", "Lubina a la sal", ("pescado",), ("lubina",))
        == "Pescados y Mariscos"
    )
    assert (
        translate_recipe_category("Picoteo", "Croquetas de boletus", ("tapa",), ())
        == "Tapas y Pintxos"
    )
    assert (
        translate_recipe_category(
            "Principal", "Carrillera ibérica a baja temperatura", (), ("carrillera",)
        )
        == "Carnes y Caza"
    )
    assert (
        translate_recipe_category(
            "Verduras", "Salteado de boletus y trufa", ("vegetariano",), ("boletus",)
        )
        == "Platos Vegetarianos y Setas"
    )
    assert (
        translate_recipe_category(
            "Frío", "Ensalada templada de burrata", (), ("burrata",)
        )
        == "Ensaladas y Huerta"
    )
    assert (
        translate_recipe_category(
            "Cuchara", "Crema de calabaza asada", (), ("calabaza",)
        )
        == "Entrantes y Cuchara"
    )

    for cat in CANONICAL_DISH_CATEGORIES:
        assert translate_recipe_category(cat, "Plato Genérico") == cat

    assert is_excluded_subrecipe(
        CulinaryRecipeRecord(
            id=1, slug="fondo-ave", title="Fondo de ave", is_subrecipe=True
        )
    )
    assert is_excluded_subrecipe(
        CulinaryRecipeRecord(
            id=2, slug="salsa-brava", title="Salsa Brava", category="Salsas"
        )
    )
    assert is_excluded_subrecipe(
        CulinaryRecipeRecord(
            id=3, slug="caldo-dashi", title="Caldo Dashi", category="Caldos"
        )
    )
    assert is_excluded_subrecipe(
        CulinaryRecipeRecord(
            id=4, slug="masa-brioche", title="Masa Brioche", category="Masas"
        )
    )
    assert not is_excluded_subrecipe(
        CulinaryRecipeRecord(
            id=5, slug="arroz-senyoret", title="Arroz del Senyoret", category="Arroces"
        )
    )


def test_acl_sensory_inference_and_overrides() -> None:
    """5D sensory inference honors ingredient cues and sensory profile overrides."""
    base_rec = CulinaryRecipeRecord(
        id=10,
        slug="solomillo-brasa-trufa",
        title="Solomillo a la brasa con trufa negra",
        category="Carnes",
        tags=("brasa", "trufa"),
        ingredients=("solomillo de vaca", "trufa"),
    )
    sensory, wtype = infer_recipe_sensory_and_type(base_rec, "Carnes y Caza")
    assert wtype == WineType.RED
    assert sensory.body >= 8.5
    assert sensory.tannins >= 8.0

    overridden = CulinaryRecipeRecord(
        id=11,
        slug="ostra-tempura",
        title="Ostras en tempura ligera",
        category="Entrantes",
        override_wine_type="Sparkling",
        override_acidity=9.4,
        override_body=4.5,
    )
    ov_sensory, ov_type = infer_recipe_sensory_and_type(overridden, "Tapas y Pintxos")
    assert ov_type == WineType.SPARKLING
    assert ov_sensory.acidity == 9.4
    assert ov_sensory.body == 4.5


def test_sqlite_end_to_end_recipe_sync_and_preserves_direct_dishes() -> None:
    """New culinary recipes project into La Carte while direct dishes stay intact."""
    db_engine = create_db_engine("sqlite:///:memory:")
    with db_engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE culinary_recipes (
                id INTEGER PRIMARY KEY,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL DEFAULT 'Principal',
                is_subrecipe INTEGER NOT NULL DEFAULT 0,
                tags TEXT NOT NULL DEFAULT '',
                chef_notes TEXT NOT NULL DEFAULT ''
            )
        """))
        conn.execute(text("""
            CREATE TABLE culinary_recipe_ingredients (
                id INTEGER PRIMARY KEY,
                recipe_id INTEGER NOT NULL,
                position INTEGER NOT NULL DEFAULT 0,
                name TEXT NOT NULL
            )
        """))
        conn.execute(text("""
            CREATE TABLE enology_dishes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                body REAL NOT NULL,
                acidity REAL NOT NULL,
                tannins REAL NOT NULL,
                fruit REAL NOT NULL,
                oak REAL NOT NULL,
                suggested_wine_type TEXT
            )
        """))
        conn.execute(text("""
            CREATE TABLE pairing_dish_recipe_links (
                dish_slug TEXT NOT NULL,
                recipe_slug TEXT NOT NULL,
                is_primary INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (dish_slug, recipe_slug)
            )
        """))
        conn.execute(text("""
            CREATE TABLE pairing_recipe_sensory_profiles (
                recipe_id INTEGER PRIMARY KEY,
                dominant_wine_type TEXT NOT NULL,
                body REAL, acidity REAL, tannins REAL, fruit REAL, oak REAL
            )
        """))

        # Insert 1 meat recipe, 1 subrecipe, 1 sauce category, and 1 pasta recipe
        conn.execute(
            text(
                "INSERT INTO culinary_recipes "
                "(id, slug, title, subtitle, category, is_subrecipe, tags) "
                "VALUES (:id, :slug, :title, :sub, :cat, :is_sub, :tags)"
            ),
            [
                {
                    "id": 1,
                    "slug": "magret-pato-higos",
                    "title": "Magret de pato con reducción de higos",
                    "sub": "Pechuga sellada y salsa dulce",
                    "cat": "Carnes",
                    "is_sub": 0,
                    "tags": "{pato,asado}",
                },
                {
                    "id": 2,
                    "slug": "demi-glace-pato",
                    "title": "Demi-glace de pato",
                    "sub": "Fondo base oscuro",
                    "cat": "Fondos",
                    "is_sub": 1,
                    "tags": "{subreceta}",
                },
                {
                    "id": 3,
                    "slug": "salsa-alioli-negro",
                    "title": "Salsa alioli de tinta",
                    "sub": "Emulsión base",
                    "cat": "Salsas",
                    "is_sub": 0,
                    "tags": "{}",
                },
                {
                    "id": 4,
                    "slug": "tagliolini-al-limone",
                    "title": "Tagliolini frescos al limone y albahaca",
                    "sub": "Pasta cítrica artesanal",
                    "cat": "Italiana",
                    "is_sub": 0,
                    "tags": "{pasta,citrico}",
                },
            ],
        )
        conn.execute(
            text(
                "INSERT INTO culinary_recipe_ingredients "
                "(id, recipe_id, position, name) VALUES (:id, :rid, :pos, :name)"
            ),
            [
                {"id": 1, "rid": 1, "pos": 1, "name": "Magret de pato"},
                {"id": 2, "rid": 4, "pos": 1, "name": "Pasta fresca al huevo"},
                {"id": 3, "rid": 4, "pos": 2, "name": "Limón de Amalfi"},
            ],
        )
        conn.execute(
            text(
                "INSERT INTO pairing_recipe_sensory_profiles "
                "(recipe_id, dominant_wine_type, acidity) VALUES (4, 'White', 9.1)"
            )
        )

    bridge = GastronomyPostgresBridge(
        pg_url=None,
        mise_en_place_base_url="http://127.0.0.1:8001",
        pg_engine=db_engine,
    )
    bridge.sync_catalog(CURATED_WINES[:2], CURATED_DISHES)
    synced = bridge.sync_recipes_as_dishes()

    # Subrecipe (id=2) and Salsas base (id=3) must be excluded!
    assert {d.id for d in synced} == {"magret-pato-higos", "tagliolini-al-limone"}

    engine = SommelierEngine(
        wines=CURATED_WINES,
        dishes=CURATED_DISHES,
        gastronomy_bridge=bridge,
    )
    all_dishes = engine.get_dishes(limit=150)
    by_id = {d.id: d for d in all_dishes}

    # New culinary recipes appear automatically with deep links and canonical categories
    assert "magret-pato-higos" in by_id
    assert by_id["magret-pato-higos"].category == "Carnes y Caza"
    assert by_id["magret-pato-higos"].recipe_slug == "magret-pato-higos"
    assert (
        by_id["magret-pato-higos"].recipe_url
        == "http://127.0.0.1:8001/recipes/magret-pato-higos"
    )
    assert "tagliolini-al-limone" in by_id
    assert by_id["tagliolini-al-limone"].category == "Pasta"
    assert by_id["tagliolini-al-limone"].suggested_wine_type == WineType.WHITE
    assert by_id["tagliolini-al-limone"].target_sensory.acidity == 9.1

    # Sub-recipes did not leak into La Carte
    assert "demi-glace-pato" not in by_id
    assert "salsa-alioli-negro" not in by_id

    # Recipe-less direct service items from enology.dishes remain untouched!
    for direct_id in ("jamon-bellota", "queso-manchego", "ostras-gallegas"):
        direct = engine.get_dish_by_id(direct_id)
        assert direct is not None
        assert direct.recipe_slug is None
        assert direct.recipe_url is None

    # Direct lookup by slug works for synced recipes
    fetched_new = engine.get_dish_by_id("magret-pato-higos")
    assert fetched_new is not None
    assert fetched_new.name == "Magret de pato con reducción de higos"


def test_settings_loads_dotenv_and_normalizes_blank_pg_url(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    """Settings reads .env automatically and normalizes empty strings to None."""
    monkeypatch.delenv("VINUM_GASTRONOMY_PG_URL", raising=False)
    monkeypatch.delenv("VINUM_MISE_EN_PLACE_BASE_URL", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "VINUM_GASTRONOMY_PG_URL=postgresql+psycopg://user:pass@127.0.0.1:5432/gastronomy\n"
        "VINUM_MISE_EN_PLACE_BASE_URL=http://127.0.0.1:8001\n",
        encoding="utf-8",
    )
    loaded = Settings(_env_file=env_file)  # type: ignore[call-arg]
    assert (
        loaded.gastronomy_pg_url
        == "postgresql+psycopg://user:pass@127.0.0.1:5432/gastronomy"
    )
    assert loaded.mise_en_place_base_url == "http://127.0.0.1:8001"

    blank = Settings(_env_file=None, gastronomy_pg_url="   ", db_path="")  # type: ignore[call-arg]
    assert blank.gastronomy_pg_url is None
    assert blank.db_path is None

    main_js = (
        Path(__file__).resolve().parent.parent / "app" / "static" / "js" / "main.js"
    ).read_text(encoding="utf-8")
    assert 'fetch("/api/v1/dishes?limit=500")' in main_js
