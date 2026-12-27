"""PostgreSQL shared-ecosystem bridge syncing Vinum Pulse with Mise en Place MD."""

from __future__ import annotations

import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode, urlparse

from sqlalchemy import Engine, create_engine, text

from app.schemas import Dish, SensoryRadar, WineProfile, WineType

CANONICAL_DISH_CATEGORIES: tuple[str, ...] = (
    "Entrantes y Cuchara",
    "Ensaladas y Huerta",
    "Tapas y Pintxos",
    "Embutidos y Quesos",
    "Pescados y Mariscos",
    "Arroces",
    "Pasta",
    "Carnes y Caza",
    "Postres y Dulces",
    "Platos Vegetarianos y Setas",
)

SUBRECIPE_BASE_CATEGORIES: frozenset[str] = frozenset(
    {
        "salsa",
        "salsas",
        "caldo",
        "caldos",
        "fondo",
        "fondos",
        "masa",
        "masas",
        "base",
        "bases",
        "subreceta",
        "sub-receta",
        "guarniciones base",
    }
)

_CATEGORY_SENSORY_DEFAULTS: dict[
    str, tuple[tuple[float, float, float, float, float], WineType]
] = {
    "Entrantes y Cuchara": ((6.2, 7.6, 2.5, 7.4, 3.0), WineType.WHITE),
    "Ensaladas y Huerta": ((5.0, 8.4, 1.5, 7.8, 1.8), WineType.WHITE),
    "Tapas y Pintxos": ((5.5, 8.0, 2.5, 7.2, 2.5), WineType.SPARKLING),
    "Embutidos y Quesos": ((7.2, 7.6, 4.5, 6.8, 5.5), WineType.FORTIFIED),
    "Pescados y Mariscos": ((5.5, 8.6, 1.4, 7.6, 2.6), WineType.WHITE),
    "Arroces": ((6.8, 7.6, 3.2, 7.8, 3.8), WineType.ROSE),
    "Pasta": ((7.0, 8.0, 4.2, 7.8, 4.5), WineType.RED),
    "Carnes y Caza": ((8.4, 7.2, 7.8, 8.0, 7.4), WineType.RED),
    "Postres y Dulces": ((8.5, 6.2, 2.0, 8.8, 6.5), WineType.FORTIFIED),
    "Platos Vegetarianos y Setas": ((6.6, 7.6, 4.2, 7.2, 4.2), WineType.RED),
}

_CATEGORY_KEYWORD_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Arroces", ("arroz", "paella", "risotto", "fideua", "meloso")),
    (
        "Pasta",
        (
            "pasta",
            "spaghetti",
            "espagueti",
            "tagliatelle",
            "pappardelle",
            "macarron",
            "lasana",
            "lasagna",
            "ravioli",
            "gnocchi",
            "fettuccine",
            "carbonara",
            "cacio e pepe",
            "tallarines",
        ),
    ),
    (
        "Postres y Dulces",
        (
            "postre",
            "dulce",
            "tarta",
            "tiramisu",
            "torrija",
            "flan",
            "bizcocho",
            "pudding",
            "creme brulee",
            "helado",
            "coulant",
            "brownie",
            "cheesecake",
            "reposteria",
        ),
    ),
    (
        "Embutidos y Quesos",
        ("embutido", "tabla de quesos", "queso curado", "jamon iberico", "cecina"),
    ),
    (
        "Tapas y Pintxos",
        (
            "tapa",
            "pintxo",
            "pincho",
            "croqueta",
            "gilda",
            "montadito",
            "aperitivo",
            "bravas",
            "tortilla",
            "ensaladilla",
        ),
    ),
    (
        "Pescados y Mariscos",
        (
            "pescado",
            "marisco",
            "lubina",
            "rodaballo",
            "merluza",
            "bacalao",
            "salmon",
            "atun",
            "rape",
            "dorada",
            "pulpo",
            "calamar",
            "chipiron",
            "gamba",
            "langostino",
            "bogavante",
            "ostra",
            "almeja",
            "mejillon",
            "ceviche",
        ),
    ),
    (
        "Platos Vegetarianos y Setas",
        (
            "seta",
            "boletus",
            "champinon",
            "hongos",
            "trufa",
            "vegetariano",
            "vegano",
            "ratatouille",
            "parmigiana",
            "berenjena",
            "alcachofa",
        ),
    ),
    (
        "Ensaladas y Huerta",
        ("ensalada", "huerta", "menestra", "escalivada", "salade", "burrata", "pisto"),
    ),
    (
        "Entrantes y Cuchara",
        (
            "entrante",
            "cuchara",
            "sopa",
            "crema",
            "salmorejo",
            "gazpacho",
            "fabada",
            "lentejas",
            "cocido",
            "potaje",
            "consome",
            "bouillabaisse",
        ),
    ),
    (
        "Carnes y Caza",
        (
            "carne",
            "caza",
            "ternera",
            "vaca",
            "buey",
            "solomillo",
            "chuleton",
            "entrecot",
            "carrillera",
            "cordero",
            "cochinillo",
            "cerdo",
            "iberico",
            "pato",
            "magret",
            "pollo",
            "conejo",
            "perdiz",
            "venado",
            "jabali",
            "rabo",
            "ossobuco",
            "bistecca",
            "ragu",
            "estofado",
            "asado",
            "wellington",
            "steak",
        ),
    ),
)

_UPSERT_WINE_SQL = text("""
    INSERT INTO enology.wines (
        slug, name, winery, appellation, country, classification, wine_type,
        vintage, price_eur, serving_temp_c, decant_minutes, glass_type,
        body, acidity, tannins, fruit, oak, tasting_notes,
        latitude, longitude, altitude_m, soil_type, climate,
        aging_potential_years, tagline, image_url
    ) VALUES (
        :slug, :name, :winery, :appellation, :country, :classification, :wine_type,
        :vintage, :price_eur, :serving_temp_c, :decant_minutes, :glass_type,
        :body, :acidity, :tannins, :fruit, :oak, :tasting_notes,
        :latitude, :longitude, :altitude_m, :soil_type, :climate,
        :aging_potential_years, :tagline, :image_url
    )
    ON CONFLICT (slug) DO UPDATE SET
        name = EXCLUDED.name,
        winery = EXCLUDED.winery,
        appellation = EXCLUDED.appellation,
        country = EXCLUDED.country,
        classification = EXCLUDED.classification,
        wine_type = EXCLUDED.wine_type,
        vintage = EXCLUDED.vintage,
        price_eur = EXCLUDED.price_eur,
        serving_temp_c = EXCLUDED.serving_temp_c,
        decant_minutes = EXCLUDED.decant_minutes,
        glass_type = EXCLUDED.glass_type,
        body = EXCLUDED.body,
        acidity = EXCLUDED.acidity,
        tannins = EXCLUDED.tannins,
        fruit = EXCLUDED.fruit,
        oak = EXCLUDED.oak,
        tasting_notes = EXCLUDED.tasting_notes,
        tagline = EXCLUDED.tagline,
        image_url = EXCLUDED.image_url
    """)

_UPSERT_DISH_SQL = text("""
    INSERT INTO enology.dishes (
        slug, name, category, description,
        body, acidity, tannins, fruit, oak, suggested_wine_type
    ) VALUES (
        :slug, :name, :category, :description,
        :body, :acidity, :tannins, :fruit, :oak, :suggested_wine_type
    )
    ON CONFLICT (slug) DO UPDATE SET
        name = EXCLUDED.name,
        category = EXCLUDED.category,
        description = EXCLUDED.description,
        body = EXCLUDED.body,
        acidity = EXCLUDED.acidity,
        tannins = EXCLUDED.tannins,
        fruit = EXCLUDED.fruit,
        oak = EXCLUDED.oak,
        suggested_wine_type = EXCLUDED.suggested_wine_type
    """)

_UPSERT_DISH_SQLITE_SQL = text("""
    INSERT INTO enology_dishes (
        slug, name, category, description,
        body, acidity, tannins, fruit, oak, suggested_wine_type
    ) VALUES (
        :slug, :name, :category, :description,
        :body, :acidity, :tannins, :fruit, :oak, :suggested_wine_type
    )
    ON CONFLICT (slug) DO UPDATE SET
        name = excluded.name,
        category = excluded.category,
        description = excluded.description,
        body = excluded.body,
        acidity = excluded.acidity,
        tannins = excluded.tannins,
        fruit = excluded.fruit,
        oak = excluded.oak,
        suggested_wine_type = excluded.suggested_wine_type
    """)

_UPSERT_RECIPE_LINK_PG_SQL = text("""
    INSERT INTO pairing.dish_recipe_links (
        dish_id, recipe_id, is_primary, match_source, confidence
    )
    SELECT d.id, :recipe_id, true, 'tag_inferred', 0.950
    FROM enology.dishes d
    WHERE d.slug = :dish_slug
    ON CONFLICT (dish_id, recipe_id) DO UPDATE SET
        is_primary = true,
        match_source = EXCLUDED.match_source,
        confidence = EXCLUDED.confidence
    """)

_FETCH_RECIPE_LINKS_SQL = text("""
    SELECT dish_slug, recipe_slug
    FROM pairing.v_dish_with_recipe
    WHERE recipe_slug IS NOT NULL
    """)

_FETCH_RECIPES_PG_SQL = text("""
    SELECT
        r.id,
        r.slug,
        r.title,
        r.subtitle,
        r.category,
        r.is_subrecipe,
        r.tags,
        r.chef_notes,
        rsp.dominant_wine_type,
        rsp.body,
        rsp.acidity,
        rsp.tannins,
        rsp.fruit,
        rsp.oak
    FROM culinary.recipes r
    LEFT JOIN pairing.recipe_sensory_profiles rsp ON rsp.recipe_id = r.id
    ORDER BY r.id ASC
    """)

_FETCH_INGREDIENTS_PG_SQL = text("""
    SELECT recipe_id, name
    FROM culinary.recipe_ingredients
    ORDER BY recipe_id ASC, position ASC
    """)

_FETCH_RECIPES_SQLITE_SQL = text("""
    SELECT
        r.id,
        r.slug,
        r.title,
        r.subtitle,
        r.category,
        r.is_subrecipe,
        r.tags,
        r.chef_notes,
        rsp.dominant_wine_type,
        rsp.body,
        rsp.acidity,
        rsp.tannins,
        rsp.fruit,
        rsp.oak
    FROM culinary_recipes r
    LEFT JOIN pairing_recipe_sensory_profiles rsp ON rsp.recipe_id = r.id
    ORDER BY r.id ASC
    """)

_FETCH_INGREDIENTS_SQLITE_SQL = text("""
    SELECT recipe_id, name
    FROM culinary_recipe_ingredients
    ORDER BY recipe_id ASC, position ASC
    """)


@dataclass(frozen=True)
class CulinaryRecipeRecord:
    """Anti-Corruption DTO projecting a Mise en Place culinary.recipes row."""

    id: int
    slug: str
    title: str
    subtitle: str = ""
    category: str = "Principal"
    is_subrecipe: bool = False
    tags: tuple[str, ...] = ()
    ingredients: tuple[str, ...] = ()
    chef_notes: str = ""
    override_wine_type: str | None = None
    override_body: float | None = None
    override_acidity: float | None = None
    override_tannins: float | None = None
    override_fruit: float | None = None
    override_oak: float | None = None


def _normalize_token(value: str) -> str:
    """Return lowercase accent-folded string for deterministic keyword matching."""
    decomposed = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).lower()


def _clamp_sensory(value: float) -> float:
    """Clamp sensory trait into valid [1.0, 10.0] interval."""
    return round(max(1.0, min(10.0, value)), 1)


def _parse_tags(raw_tags: object) -> tuple[str, ...]:
    """Normalize PostgreSQL text[] or CSV/JSON string into a tuple of strings."""
    if raw_tags is None:
        return ()
    if isinstance(raw_tags, (list, tuple)):
        return tuple(str(t).strip() for t in raw_tags if str(t).strip())
    raw_str = str(raw_tags).strip().strip("{}")
    if not raw_str:
        return ()
    return tuple(tok.strip().strip('"') for tok in raw_str.split(",") if tok.strip())


def is_excluded_subrecipe(recipe: CulinaryRecipeRecord) -> bool:
    """Return True when a culinary recipe is a pure base/sub-recipe."""
    if recipe.is_subrecipe:
        return True
    cat_key = _normalize_token(recipe.category).strip()
    if cat_key in SUBRECIPE_BASE_CATEGORIES:
        return True
    tag_keys = {_normalize_token(t).strip() for t in recipe.tags}
    return bool(tag_keys & {"subreceta", "sub-receta", "fondo-base", "salsa-base"})


def translate_recipe_category(
    raw_category: str,
    title: str,
    tags: tuple[str, ...] = (),
    ingredients: tuple[str, ...] = (),
) -> str:
    """Translate culinary category, tags, and ingredients into 10 La Carte sections."""
    norm_raw = _normalize_token(raw_category).strip()
    for canonical in CANONICAL_DISH_CATEGORIES:
        if _normalize_token(canonical) == norm_raw:
            return canonical

    title_and_tags = _normalize_token(" ".join([raw_category, title, *tags]))
    for canonical, keywords in _CATEGORY_KEYWORD_RULES:
        if any(kw in title_and_tags for kw in keywords):
            return canonical

    ingredient_text = _normalize_token(" ".join(ingredients))
    for canonical, keywords in _CATEGORY_KEYWORD_RULES:
        if any(kw in ingredient_text for kw in keywords):
            return canonical

    if "principal" in norm_raw:
        return "Carnes y Caza"
    return "Entrantes y Cuchara"


_SENSORY_TEXT_MODIFIERS: tuple[
    tuple[tuple[str, ...], tuple[float, float, float, float, float], WineType | None],
    ...,
] = (
    (
        ("brasa", "asado", "ahumado", "guiso", "estofado"),
        (0.7, 0.0, 0.0, 0.0, 1.0),
        None,
    ),
    (
        ("citrico", "limon", "vinagre", "tomate", "ceviche"),
        (0.0, 0.8, 0.0, 0.0, 0.0),
        None,
    ),
    (
        ("trufa", "boletus", "carrillera", "caza", "ragu"),
        (0.8, 0.0, 1.4, 0.0, 0.0),
        WineType.RED,
    ),
    (
        ("ostras", "fritura", "croqueta"),
        (0.0, 0.6, 0.0, 0.0, 0.0),
        WineType.SPARKLING,
    ),
    (
        ("chocolate", "caramelo", "pedro ximenez"),
        (0.0, 0.0, 0.0, 0.6, 0.8),
        WineType.FORTIFIED,
    ),
)


def _opt_float(value: object) -> float | None:
    """Convert optional DB numeric column into float or None."""
    return float(value) if value is not None else None  # type: ignore[arg-type]


def _opt_str(value: object) -> str | None:
    """Convert optional DB text column into str or None."""
    return str(value) if value is not None else None


def _apply_ingredient_sensory_modifiers(
    text_blob: str,
    body: float,
    acidity: float,
    tannins: float,
    fruit: float,
    oak: float,
    wine_type: WineType,
) -> tuple[float, float, float, float, float, WineType]:
    """Adjust 5D sensory profile based on culinary techniques and key ingredients."""
    vec = [body, acidity, tannins, fruit, oak]
    inferred = wine_type
    for keywords, deltas, override_type in _SENSORY_TEXT_MODIFIERS:
        if any(k in text_blob for k in keywords):
            for idx, delta in enumerate(deltas):
                vec[idx] += delta
            if override_type is not None:
                inferred = override_type
    return vec[0], vec[1], vec[2], vec[3], vec[4], inferred


def infer_recipe_sensory_and_type(
    recipe: CulinaryRecipeRecord, canonical_category: str
) -> tuple[SensoryRadar, WineType]:
    """Infer 5D sensory target and suggested wine type with override support."""
    base_vec, base_type = _CATEGORY_SENSORY_DEFAULTS[canonical_category]
    text_blob = _normalize_token(
        " ".join([recipe.title, recipe.subtitle, *recipe.tags, *recipe.ingredients])
    )
    body, acidity, tannins, fruit, oak, inferred_type = (
        _apply_ingredient_sensory_modifiers(
            text_blob,
            base_vec[0],
            base_vec[1],
            base_vec[2],
            base_vec[3],
            base_vec[4],
            base_type,
        )
    )

    final_type = inferred_type
    if recipe.override_wine_type:
        final_type = WineType(recipe.override_wine_type)

    sensory = SensoryRadar(
        body=_clamp_sensory(
            recipe.override_body if recipe.override_body is not None else body
        ),
        acidity=_clamp_sensory(
            recipe.override_acidity if recipe.override_acidity is not None else acidity
        ),
        tannins=_clamp_sensory(
            recipe.override_tannins if recipe.override_tannins is not None else tannins
        ),
        fruit=_clamp_sensory(
            recipe.override_fruit if recipe.override_fruit is not None else fruit
        ),
        oak=_clamp_sensory(
            recipe.override_oak if recipe.override_oak is not None else oak
        ),
    )
    return sensory, final_type


def build_recipe_url(base_url: str, recipe_slug: str | None) -> str | None:
    """Compose a deep-link URL to Mise en Place MD without hardcoding hosts in DB."""
    if not recipe_slug:
        return None
    return f"{base_url.rstrip('/')}/recipes/{recipe_slug}"


def sanitize_http_base_url(base_url: str) -> str:
    """Allow only clean http/https base URLs for Triad contextual bridge links."""
    cleaned = base_url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return ""
    return cleaned


def build_triad_dinner_links(
    mise_en_place_base_url: str,
    larder_ledger_base_url: str,
    wine_id: str,
    wine_type: str | None = None,
    user_id: str = "sommelier",
) -> dict[str, str]:
    """Build contextual deep-link URLs to Mise en Place MD and Larder-Ledger."""
    links: dict[str, str] = {}
    safe_mise = sanitize_http_base_url(mise_en_place_base_url)
    if safe_mise:
        params: dict[str, str] = {"bottle": wine_id}
        if wine_type:
            params["wine_type"] = wine_type
        links["mise_en_place_url"] = f"{safe_mise}/?{urlencode(params)}"
    safe_larder = sanitize_http_base_url(larder_ledger_base_url)
    if safe_larder:
        larder_params = urlencode({"wine": wine_id, "intent": "dinner"})
        api_params = urlencode({"user_id": user_id})
        links["larder_ledger_url"] = f"{safe_larder}/?{larder_params}"
        links["larder_zero_waste_api_url"] = (
            f"{safe_larder}/api/v1/triad/zero-waste-match?{api_params}"
        )
    return links


def _dish_to_upsert_params(dish: Dish) -> dict[str, object]:
    """Serialize a Dish schema into SQL upsert parameters for enology.dishes."""
    return {
        "slug": dish.id,
        "name": dish.name,
        "category": dish.category,
        "description": dish.description,
        "body": dish.target_sensory.body,
        "acidity": dish.target_sensory.acidity,
        "tannins": dish.target_sensory.tannins,
        "fruit": dish.target_sensory.fruit,
        "oak": dish.target_sensory.oak,
        "suggested_wine_type": (
            str(dish.suggested_wine_type)
            if dish.suggested_wine_type is not None
            else None
        ),
    }


def _wine_to_upsert_params(wine: WineProfile) -> dict[str, object]:
    """Serialize a WineProfile schema into SQL upsert parameters."""
    return {
        "slug": wine.id,
        "name": wine.name,
        "winery": wine.winery,
        "appellation": wine.appellation,
        "country": wine.country,
        "classification": wine.classification,
        "wine_type": str(wine.wine_type),
        "vintage": wine.vintage,
        "price_eur": wine.price_eur,
        "serving_temp_c": wine.serving_temp_c,
        "decant_minutes": wine.decant_minutes,
        "glass_type": wine.glass_type,
        "body": wine.sensory.body,
        "acidity": wine.sensory.acidity,
        "tannins": wine.sensory.tannins,
        "fruit": wine.sensory.fruit,
        "oak": wine.sensory.oak,
        "tasting_notes": wine.tasting_notes,
        "latitude": wine.latitude,
        "longitude": wine.longitude,
        "altitude_m": wine.altitude_m,
        "soil_type": wine.soil_type,
        "climate": wine.climate,
        "aging_potential_years": wine.aging_potential_years,
        "tagline": wine.tagline,
        "image_url": wine.image_url,
    }


class GastronomyPostgresBridge:
    """Syncs Vinum Pulse catalog with Mise en Place MD via Anti-Corruption Layer."""

    def __init__(
        self,
        pg_url: str | None,
        mise_en_place_base_url: str,
        pg_engine: Engine | None = None,
    ) -> None:
        self._mise_base_url = mise_en_place_base_url.rstrip("/")
        if pg_engine is not None:
            self._engine: Engine | None = pg_engine
        elif pg_url:
            self._engine = create_engine(pg_url, pool_pre_ping=True)
        else:
            self._engine = None

    @property
    def enabled(self) -> bool:
        """Return whether the shared PostgreSQL bridge is configured."""
        return self._engine is not None

    def sync_catalog(self, wines: list[WineProfile], dishes: list[Dish]) -> int:
        """Idempotently upsert wines and dishes into PostgreSQL enology schema."""
        if self._engine is None:
            return 0

        wine_params = [_wine_to_upsert_params(w) for w in wines]
        dish_params = [_dish_to_upsert_params(d) for d in dishes]
        is_sqlite = self._engine.dialect.name == "sqlite"

        with self._engine.begin() as conn:
            if wine_params and not is_sqlite:
                conn.execute(_UPSERT_WINE_SQL, wine_params)
            if dish_params:
                stmt = _UPSERT_DISH_SQLITE_SQL if is_sqlite else _UPSERT_DISH_SQL
                conn.execute(stmt, dish_params)
        return len(wine_params) + len(dish_params)

    def fetch_dish_recipe_links(self) -> dict[str, str]:
        """Return mapping {dish_slug: recipe_slug} from pairing.v_dish_with_recipe."""
        if self._engine is None:
            return {}
        if self._engine.dialect.name == "sqlite":
            stmt = text(
                "SELECT dish_slug, recipe_slug FROM pairing_dish_recipe_links "
                "WHERE is_primary = 1"
            )
            with self._engine.connect() as conn:
                rows = conn.execute(stmt).all()
            return {str(d): str(r) for d, r in rows}

        with self._engine.connect() as conn:
            rows = conn.execute(_FETCH_RECIPE_LINKS_SQL).all()
        return {str(dish_slug): str(recipe_slug) for dish_slug, recipe_slug in rows}

    def attach_recipe_link(self, dish: Dish, links: dict[str, str]) -> Dish:
        """Return Dish enriched with recipe_slug and deep-link URL when linked."""
        slug = links.get(dish.id)
        if not slug:
            return dish
        return dish.model_copy(
            update={
                "recipe_slug": slug,
                "recipe_url": build_recipe_url(self._mise_base_url, slug),
            }
        )

    @staticmethod
    def _build_recipe_record(
        row: Sequence[Any], ingredients_by_id: dict[int, list[str]]
    ) -> CulinaryRecipeRecord:
        """Convert a DB tuple row into a typed CulinaryRecipeRecord."""
        rid = int(row[0])
        return CulinaryRecipeRecord(
            id=rid,
            slug=str(row[1]),
            title=str(row[2]),
            subtitle=str(row[3] or ""),
            category=str(row[4] or "Principal"),
            is_subrecipe=bool(row[5]),
            tags=_parse_tags(row[6]),
            ingredients=tuple(ingredients_by_id.get(rid, [])),
            chef_notes=str(row[7] or ""),
            override_wine_type=_opt_str(row[8]),
            override_body=_opt_float(row[9]),
            override_acidity=_opt_float(row[10]),
            override_tannins=_opt_float(row[11]),
            override_fruit=_opt_float(row[12]),
            override_oak=_opt_float(row[13]),
        )

    def fetch_culinary_recipes(self) -> list[CulinaryRecipeRecord]:
        """Load culinary recipes, ingredients, and sensory overrides from DB."""
        if self._engine is None:
            return []

        is_sqlite = self._engine.dialect.name == "sqlite"
        rec_sql = _FETCH_RECIPES_SQLITE_SQL if is_sqlite else _FETCH_RECIPES_PG_SQL
        ing_sql = (
            _FETCH_INGREDIENTS_SQLITE_SQL if is_sqlite else _FETCH_INGREDIENTS_PG_SQL
        )

        with self._engine.connect() as conn:
            recipe_rows = conn.execute(rec_sql).all()
            ing_rows = conn.execute(ing_sql).all()

        ingredients_by_id: dict[int, list[str]] = {}
        for recipe_id, ing_name in ing_rows:
            ingredients_by_id.setdefault(int(recipe_id), []).append(str(ing_name))

        return [
            self._build_recipe_record(row, ingredients_by_id) for row in recipe_rows
        ]

    def project_recipe_to_dish(self, recipe: CulinaryRecipeRecord) -> Dish | None:
        """Translate a Mise en Place recipe into a La Carte Dish via ACL."""
        if is_excluded_subrecipe(recipe):
            return None
        canonical_category = translate_recipe_category(
            raw_category=recipe.category,
            title=recipe.title,
            tags=recipe.tags,
            ingredients=recipe.ingredients,
        )
        sensory, wine_type = infer_recipe_sensory_and_type(recipe, canonical_category)
        description = (
            recipe.subtitle.strip()
            or recipe.chef_notes.strip()
            or f"Receta de Mise en Place MD ({recipe.category})."
        )
        return Dish(
            id=recipe.slug,
            name=recipe.title,
            category=canonical_category,
            description=description,
            target_sensory=sensory,
            suggested_wine_type=wine_type,
            recipe_slug=recipe.slug,
            recipe_url=build_recipe_url(self._mise_base_url, recipe.slug),
        )

    def fetch_synced_dishes(self) -> list[Dish]:
        """Project all eligible Mise en Place recipes as La Carte Dish objects."""
        projected: list[Dish] = []
        for recipe in self.fetch_culinary_recipes():
            dish = self.project_recipe_to_dish(recipe)
            if dish is not None:
                projected.append(dish)
        return projected

    def _persist_projected_dishes(
        self, pairs: list[tuple[CulinaryRecipeRecord, Dish]]
    ) -> None:
        """Persist projected dishes and primary recipe links into DB."""
        if self._engine is None or not pairs:
            return
        is_sqlite = self._engine.dialect.name == "sqlite"
        dish_params = [_dish_to_upsert_params(dish) for _, dish in pairs]
        with self._engine.begin() as conn:
            stmt = _UPSERT_DISH_SQLITE_SQL if is_sqlite else _UPSERT_DISH_SQL
            conn.execute(stmt, dish_params)
            if is_sqlite:
                link_rows = [
                    {"dish_slug": dish.id, "recipe_slug": recipe.slug}
                    for recipe, dish in pairs
                ]
                conn.execute(
                    text(
                        "INSERT OR REPLACE INTO pairing_dish_recipe_links "
                        "(dish_slug, recipe_slug, is_primary) "
                        "VALUES (:dish_slug, :recipe_slug, 1)"
                    ),
                    link_rows,
                )
            else:
                link_params = [
                    {"dish_slug": dish.id, "recipe_id": recipe.id}
                    for recipe, dish in pairs
                ]
                conn.execute(_UPSERT_RECIPE_LINK_PG_SQL, link_params)

    def sync_recipes_as_dishes(self) -> list[Dish]:
        """Project and persist eligible culinary recipes into enology & pairing."""
        pairs: list[tuple[CulinaryRecipeRecord, Dish]] = []
        for recipe in self.fetch_culinary_recipes():
            dish = self.project_recipe_to_dish(recipe)
            if dish is not None:
                pairs.append((recipe, dish))
        self._persist_projected_dishes(pairs)
        return [dish for _, dish in pairs]
