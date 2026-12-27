"""Pydantic data models and enums for Vinum Pulse sommelier pairing engine."""

from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class WineType(StrEnum):
    """Enumeration of wine types."""

    RED = "Red"
    WHITE = "White"
    SPARKLING = "Sparkling"
    FORTIFIED = "Fortified"
    ROSE = "Rose"
    VERMOUTH = "Vermouth"


class SensoryRadar(BaseModel):
    """5-axis sensory taste profile scaled from 1.0 (subtle) to 10.0 (intense)."""

    body: float = Field(
        ...,
        ge=1.0,
        le=10.0,
        description="Body and texture density on palate (1.0 to 10.0).",
    )
    acidity: float = Field(
        ...,
        ge=1.0,
        le=10.0,
        description="Acidity, tartness, and freshness (1.0 to 10.0).",
    )
    tannins: float = Field(
        ...,
        ge=1.0,
        le=10.0,
        description="Tannic grip and astringency structure (1.0 to 10.0).",
    )
    fruit: float = Field(
        ...,
        ge=1.0,
        le=10.0,
        description="Primary and secondary fruit expression (1.0 to 10.0).",
    )
    oak: float = Field(
        ...,
        ge=1.0,
        le=10.0,
        description="Oak maturation, vanilla, and toast character (1.0 to 10.0).",
    )


class WineProfile(BaseModel):
    """Complete profile of a curated wine in the cellar catalog."""

    id: str = Field(
        ...,
        min_length=1,
        description="Unique URL-friendly wine identifier slug.",
    )
    name: str = Field(
        ...,
        min_length=1,
        description="Commercial label name of the wine.",
    )
    winery: str = Field(
        ...,
        min_length=1,
        description="Name of the producing winery or bodega.",
    )
    appellation: str = Field(
        ...,
        min_length=1,
        description=(
            "Official Protected Designation of Origin "
            "(D.O. / D.O.Ca. / D.O.Q. / AOC / DOC / DOCG / PDO)."
        ),
    )
    country: str = Field(
        default="España",
        min_length=1,
        description="Producing country (España, Francia, Italia, Inglaterra).",
    )
    classification: str = Field(
        default="D.O.",
        min_length=1,
        description="Regulatory appellation tier (D.O., D.O.Ca., D.O.Q., AOC, DOC, DOCG, PDO).",
    )
    wine_type: WineType = Field(
        ...,
        description="Enological wine category.",
    )
    vintage: int = Field(
        ...,
        ge=1900,
        le=2100,
        description="Harvest vintage year.",
    )
    price_eur: float = Field(
        ...,
        gt=0.0,
        description="Current market price in euros.",
    )
    serving_temp_c: float = Field(
        ...,
        ge=4.0,
        le=22.0,
        description="Optimal serving temperature in degrees Celsius.",
    )
    decant_minutes: int = Field(
        default=0,
        ge=0,
        description="Recommended decanting or aeration time in minutes.",
    )
    glass_type: str = Field(
        ...,
        min_length=1,
        description="Recommended glassware geometry (e.g. Burdeos, Borgoña, Tulipa).",
    )
    sensory: SensoryRadar = Field(
        ...,
        description="5-dimensional sensory radar profile.",
    )
    tasting_notes: str = Field(
        ...,
        min_length=1,
        description="Sommelier tasting notes and aromatic descriptors.",
    )
    latitude: float = Field(
        default=40.4168,
        description="Winery geographic latitude.",
    )
    longitude: float = Field(
        default=-3.7038,
        description="Winery geographic longitude.",
    )
    altitude_m: int = Field(
        default=500,
        ge=0,
        le=3000,
        description="Vineyard altitude above sea level in meters.",
    )
    soil_type: str = Field(
        default="Arcilloso-calcáreo",
        description="Terroir soil classification.",
    )
    climate: str = Field(
        default="Continental",
        description="Regional meso-climate type.",
    )
    aging_potential_years: int = Field(
        default=5,
        ge=1,
        le=100,
        description="Estimated aging potential in cellar.",
    )
    tagline: str = Field(
        default="",
        description="Concise sensory hook for consumers.",
    )
    bottle_silhouette: str = Field(
        default="",
        description=(
            "Editorial SVG bottle silhouette style "
            "(Bordelesa, Borgoña, Jerezana, Espumosa)."
        ),
    )
    image_url: str | None = Field(
        default=None,
        description="Optional URL to bottle or label image.",
    )

    @model_validator(mode="after")
    def populate_silhouette(self) -> "WineProfile":
        """Auto-populate bottle silhouette geometry if not provided explicitly."""
        if not self.bottle_silhouette:
            if (
                self.wine_type in (WineType.FORTIFIED, WineType.VERMOUTH)
                or "Jerez" in self.appellation
            ):
                self.bottle_silhouette = "Jerezana"
            elif self.wine_type == WineType.SPARKLING:
                self.bottle_silhouette = "Espumosa"
            elif self.glass_type == "Borgoña" or any(
                k in self.appellation
                for k in ("Bierzo", "Ribeira Sacra", "Priorat", "Bourgogne", "Piemonte")
            ):
                self.bottle_silhouette = "Borgoña"
            else:
                self.bottle_silhouette = "Bordelesa"
        return self


class WineCreateRequest(BaseModel):
    """Payload to manually register a new wine in the global catalog."""

    name: str = Field(
        ...,
        min_length=1,
        max_length=256,
        description="Commercial label name of the wine.",
    )
    vintage: int = Field(
        ...,
        ge=1900,
        le=2100,
        description="Harvest vintage year.",
    )
    winery: str = Field(
        ...,
        min_length=1,
        max_length=256,
        description="Name of the producing winery or bodega.",
    )
    wine_type: WineType | None = Field(
        default=None,
        description="Optional enological category; inferred deterministically if omitted.",
    )
    price_eur: float | None = Field(
        default=None,
        gt=0.0,
        description="Optional retail bottle price in EUR; estimated if omitted.",
    )
    appellation: str | None = Field(
        default=None,
        description="Protected Designation of Origin (required if winery is new and country omitted).",
    )
    country: str | None = Field(
        default=None,
        description="Producing country (España, Francia, Italia, Inglaterra, etc.).",
    )
    classification: str | None = Field(
        default=None,
        description="Regulatory appellation tier (D.O., D.O.Ca., AOC, DOC, DOCG, PDO).",
    )
    latitude: float | None = Field(
        default=None,
        ge=-90.0,
        le=90.0,
        description="Optional winery geographic latitude.",
    )
    longitude: float | None = Field(
        default=None,
        ge=-180.0,
        le=180.0,
        description="Optional winery geographic longitude.",
    )
    altitude_m: int | None = Field(
        default=None,
        ge=0,
        le=3000,
        description="Optional vineyard altitude in meters.",
    )
    soil_type: str | None = Field(
        default=None,
        description="Optional terroir soil classification.",
    )
    climate: str | None = Field(
        default=None,
        description="Optional regional meso-climate classification.",
    )
    tasting_notes: str | None = Field(
        default=None,
        description="Optional custom tasting notes; generated automatically if omitted.",
    )
    tagline: str | None = Field(
        default=None,
        description="Optional consumer sensory hook; generated automatically if omitted.",
    )


class Dish(BaseModel):
    """Gastronomic dish with culinary attributes and target sensory requirement."""

    id: str = Field(
        ...,
        min_length=1,
        description="Unique dish identifier slug.",
    )
    name: str = Field(
        ...,
        min_length=1,
        description="Traditional gastronomic name of the dish.",
    )
    category: str = Field(
        ...,
        min_length=1,
        description="Culinary category (e.g. Carnes, Arroces, Pescados, Embutidos).",
    )
    description: str = Field(
        ...,
        min_length=1,
        description="Culinary elaboration and sensory highlights.",
    )
    target_sensory: SensoryRadar = Field(
        ...,
        description="Ideal sensory profile required in wine to complement the dish.",
    )
    suggested_wine_type: WineType | None = Field(
        default=None,
        description="Recommended default wine category for this dish.",
    )
    recipe_slug: str | None = Field(
        default=None,
        description="Linked recipe slug in Mise en Place MD when available.",
    )
    recipe_url: str | None = Field(
        default=None,
        description="Direct deep-link URL to the recipe in Mise en Place MD.",
    )


class DishPairingRequest(BaseModel):
    """Incoming request to recommend an optimal wine pairing for a dish."""

    dish_id: str = Field(
        ...,
        min_length=1,
        description="Identifier of the target dish from the catalog.",
    )
    max_budget_eur: float = Field(
        ...,
        gt=0.0,
        description="Maximum allowed bottle budget in euros.",
    )
    preferred_type: WineType | None = Field(
        default=None,
        description="Optional wine type preference filter.",
    )
    preferred_country: str | None = Field(
        default=None,
        description=(
            "Optional producing country filter "
            "(España, Francia, Italia, Inglaterra)."
        ),
    )
    user_id: str = Field(
        default="sommelier",
        min_length=1,
        max_length=128,
        description="Cellar owner identifier for soft sensory feedback bias.",
    )


class PairingRecommendation(BaseModel):
    """Algorithmic sommelier recommendation containing primary and alternative wines."""

    dish_name: str = Field(
        ...,
        description="Name of the evaluated gastronomic dish.",
    )
    compatibility_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Sensory affinity compatibility index from 0.0 to 100.0%.",
    )
    primary_wine: WineProfile = Field(
        ...,
        description="Top-ranked wine matching sensory profile within budget.",
    )
    alternative_wines: list[WineProfile] = Field(
        default_factory=list,
        description="Alternative pairing options within budget.",
    )
    target_sensory: SensoryRadar = Field(
        ...,
        description="Sensory profile demanded by the dish.",
    )
    sommelier_explanation: str = Field(
        ...,
        description="Expert sommelier rationale detailing taste and structural harmony.",
    )
    fallback_note: str | None = Field(
        default=None,
        description=(
            "Advisory note when style or country preference was gracefully relaxed "
            "to satisfy the requested budget."
        ),
    )
    dish_recipe_slug: str | None = Field(
        default=None,
        description="Primary recipe slug in Mise en Place MD linked to the evaluated dish.",
    )
    dish_recipe_url: str | None = Field(
        default=None,
        description="Direct deep-link URL to the dish recipe in Mise en Place MD.",
    )
    sensory_bias_applied: bool = Field(
        default=False,
        description="True when user cellar ratings gently nudged ranking.",
    )


class RegionSummary(BaseModel):
    """Summary of a wine region and its representation in the catalog."""

    appellation: str = Field(..., description="Name of the Appellation / D.O.")
    country: str = Field(
        default="España",
        description="Producing country (España, Francia, Italia, Inglaterra).",
    )
    classification: str = Field(
        default="D.O.",
        description="Regulatory classification (D.O., D.O.Ca., AOC, DOC, DOCG, PDO).",
    )
    wine_count: int = Field(..., ge=0, description="Number of cataloged wines.")
    climate_type: str = Field(..., description="Regional climate classification.")
    autonomous_community: str | None = Field(
        default=None, description="Region or Autonomous Community."
    )
    signature_grape: str | None = Field(
        default=None, description="Signature grape variety."
    )
    soil: str | None = Field(
        default=None, description="Characteristic soil composition."
    )
    coordinates: list[float] | None = Field(
        default=None, description="Regional centroid coordinates [lon, lat]."
    )


class GeoJsonGeometry(BaseModel):
    """GeoJSON geometry definition for Point coordinates."""

    type: str = Field(default="Point", description="GeoJSON geometry type.")
    coordinates: list[float] = Field(
        ...,
        min_length=2,
        max_length=2,
        description="GeoJSON coordinates array [longitude, latitude].",
    )


class GeoJsonFeature(BaseModel):
    """GeoJSON feature with properties and point geometry."""

    type: str = Field(default="Feature", description="GeoJSON Feature type.")
    id: str = Field(..., min_length=1, description="Feature identifier slug.")
    geometry: GeoJsonGeometry = Field(
        ..., description="Geometry coordinate definition."
    )
    properties: dict[str, Any] = Field(
        ..., description="Feature properties and terroir attributes."
    )


class GeoJsonFeatureCollection(BaseModel):
    """RFC 7946 GeoJSON FeatureCollection container."""

    type: str = Field(
        default="FeatureCollection",
        description="GeoJSON FeatureCollection type.",
    )
    features: list[GeoJsonFeature] = Field(
        default_factory=list,
        description="Collection of cartographic features.",
    )


class CellarItem(BaseModel):
    """Personal cellar bottle entry."""

    id: str = Field(..., description="Unique cellar item record ID.")
    wine_id: str = Field(..., description="Referenced wine identifier slug.")
    user_id: str = Field(default="sommelier", description="Cellar owner identifier.")
    quantity: int = Field(ge=1, default=1, description="Number of bottles in stock.")
    purchase_price_eur: float = Field(
        ge=0.0, default=0.0, description="Acquisition cost."
    )
    storage_location: str = Field(
        default="Bodega Principal", description="Storage location."
    )
    notes: str = Field(default="", description="Personal sommelier notes.")
    personal_rating: int | None = Field(
        default=None,
        ge=1,
        le=5,
        description="Personal tasting rating from 1 to 5 stars.",
    )
    tasting_notes: str = Field(
        default="", description="Personal tasting impressions recorded by user."
    )
    wine: WineProfile | None = Field(
        default=None, description="Detailed wine profile if resolved."
    )


class CellarCreateRequest(BaseModel):
    """Payload to add or update bottles in personal cellar."""

    wine_id: str = Field(..., min_length=1, description="Wine identifier slug.")
    quantity: int = Field(default=1, ge=1, description="Number of bottles.")
    purchase_price_eur: float = Field(
        default=0.0, ge=0.0, description="Purchase price."
    )
    storage_location: str = Field(default="Bodega Principal", description="Location.")
    notes: str = Field(default="", description="Personal notes.")
    personal_rating: int | None = Field(
        default=None, ge=1, le=5, description="Optional personal 1-5 star rating."
    )
    tasting_notes: str = Field(
        default="", description="Optional personal tasting impressions."
    )


class CellarUpdateRequest(BaseModel):
    """Payload to update personal rating, tasting notes, or storage metadata."""

    personal_rating: int | None = Field(
        default=None, ge=1, le=5, description="Updated 1-5 star rating."
    )
    tasting_notes: str | None = Field(
        default=None, description="Updated personal tasting impressions."
    )
    notes: str | None = Field(default=None, description="Updated cellar notes.")
    storage_location: str | None = Field(
        default=None, description="Updated storage shelf/location."
    )


class CellarImportRequest(BaseModel):
    """Portable JSON or CSV backup payload to restore cellar bottles."""

    items: list[CellarCreateRequest] | None = Field(
        default=None, description="Structured cellar entries from JSON export."
    )
    raw_csv: str | None = Field(
        default=None, description="Raw CSV backup exported by Vinum Pulse."
    )

    @model_validator(mode="after")
    def validate_import_source(self) -> "CellarImportRequest":
        """Require either structured items or raw_csv backup text."""
        if self.items is None and (self.raw_csv is None or not self.raw_csv.strip()):
            raise ValueError("Provide either 'items' or non-empty 'raw_csv'.")
        return self


class CellarImportResponse(BaseModel):
    """Summary returned after restoring a cellar backup."""

    imported: int = Field(..., ge=0, description="Number of entries imported.")
    skipped: int = Field(
        ..., ge=0, description="Entries skipped due to unknown wine_id."
    )
    items: list[CellarItem] = Field(
        default_factory=list, description="Current cellar items after import."
    )


class CellarConsumeRequest(BaseModel):
    """Payload for 1-click bottle uncorking with optional quick feedback."""

    quantity: int = Field(
        default=1, ge=1, le=24, description="Number of bottles to consume."
    )
    personal_rating: int | None = Field(
        default=None, ge=1, le=5, description="Optional quick 1-5 star rating."
    )
    tasting_notes: str = Field(
        default="",
        max_length=1000,
        description="Optional quick tasting impression saved on uncork.",
    )


class SensoryBiasVector(BaseModel):
    """Bounded per-dimension sensory preference bias derived from user ratings."""

    body: float = Field(default=0.0, ge=-0.6, le=0.6)
    acidity: float = Field(default=0.0, ge=-0.6, le=0.6)
    tannins: float = Field(default=0.0, ge=-0.6, le=0.6)
    fruit: float = Field(default=0.0, ge=-0.6, le=0.6)
    oak: float = Field(default=0.0, ge=-0.6, le=0.6)
    sample_count: int = Field(
        default=0, ge=0, description="Number of rated cellar items/events included."
    )


class CellarConsumeResponse(BaseModel):
    """Result returned after uncorking one or more bottles from personal cellar."""

    status: Literal["decremented", "depleted"]
    item_id: str
    wine_id: str
    consumed_quantity: int = Field(..., ge=1)
    remaining_quantity: int = Field(..., ge=0)
    personal_rating: int | None = Field(default=None, ge=1, le=5)
    tasting_notes: str = ""
    consumed_at: str
    sensory_bias: SensoryBiasVector


class LabelMatchCandidate(BaseModel):
    """Existing catalog wine candidate matching an uploaded label scan."""

    wine_id: str
    name: str
    winery: str
    vintage: int
    appellation: str
    country: str
    wine_type: WineType
    price_eur: float
    match_score: float = Field(..., ge=0.0, le=1.0)


class LabelScanResponse(BaseModel):
    """Structured metadata extracted from a sanitized wine label photograph."""

    name: str | None = None
    winery: str | None = None
    vintage: int | None = Field(default=None, ge=1900, le=2100)
    appellation: str | None = None
    country: str | None = None
    grape: str | None = None
    wine_type: WineType | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    provider: str
    sanitized_mime_type: str = "image/webp"
    sanitized_size_bytes: int = Field(..., ge=1)
    exif_stripped: bool = True
    catalog_matches: list[LabelMatchCandidate] = Field(default_factory=list)


class CellarBreakdownItem(BaseModel):
    """Diversification share entry for country, appellation, or wine type."""

    name: str = Field(..., description="Dimension label (country, D.O., or wine type).")
    bottles: int = Field(..., ge=0, description="Bottle count in this bucket.")
    market_value_eur: float = Field(
        ..., ge=0.0, description="Current market value in EUR."
    )
    share_pct: float = Field(
        ..., ge=0.0, le=100.0, description="Percentage share of total cellar bottles."
    )


class DrinkingWindowAlert(BaseModel):
    """Prioritized vintage drinking-window alert for a cellar bottle entry."""

    item_id: str = Field(..., description="Cellar item identifier.")
    wine_id: str = Field(..., description="Referenced wine slug.")
    wine_name: str = Field(..., description="Commercial wine name.")
    winery: str = Field(..., description="Producing winery.")
    appellation: str = Field(..., description="Appellation / D.O.")
    vintage: int = Field(..., description="Bottle vintage year.")
    quantity: int = Field(..., ge=1, description="Number of bottles in stock.")
    storage_location: str = Field(..., description="Storage shelf/location.")
    semaphore: Literal["amber", "gold", "green"] = Field(
        ..., description="Urgency semaphore ('amber' urgent -> 'gold' -> 'green')."
    )
    years_remaining: int = Field(
        ..., description="Remaining years until optimal drinking window closes."
    )
    peak_end_year: int = Field(
        ..., description="Final year of optimal drinking window."
    )
    window_label: str = Field(..., description="Human-readable drinking window label.")
    wine_type: str = Field(
        default="Red", description="Wine style code for Triad dinner suggestions."
    )
    suggested_dish_id: str | None = Field(
        default=None, description="Best-matching catalog dish ID for this bottle."
    )
    suggested_dish_name: str | None = Field(
        default=None, description="Best-matching catalog dish name for this bottle."
    )
    mise_en_place_url: str | None = Field(
        default=None, description="Contextual bridge URL to Mise en Place MD."
    )
    larder_ledger_url: str | None = Field(
        default=None, description="Contextual bridge URL to Larder-Ledger."
    )
    larder_zero_waste_api_url: str | None = Field(
        default=None,
        description="Larder-Ledger FEFO zero-waste dinner matcher API URL.",
    )


class CellarAnalyticsResponse(BaseModel):
    """Aggregated valuation, diversification, and maturity analytics for a cellar."""

    user_id: str = Field(default="sommelier", description="Cellar owner identifier.")
    total_bottles: int = Field(..., ge=0, description="Total bottles stored.")
    unique_labels: int = Field(
        ..., ge=0, description="Number of distinct cellar entries."
    )
    total_acquisition_cost_eur: float = Field(
        ..., ge=0.0, description="Sum of acquisition costs across all bottles."
    )
    total_market_value_eur: float = Field(
        ..., ge=0.0, description="Current estimated catalog market value in EUR."
    )
    unrealized_gain_eur: float = Field(
        ..., description="Unrealized valuation gain/loss in EUR."
    )
    unrealized_gain_pct: float = Field(
        ..., description="Unrealized valuation gain/loss percentage."
    )
    average_bottle_value_eur: float = Field(
        ..., ge=0.0, description="Average market value per bottle in EUR."
    )
    diversification_by_country: list[CellarBreakdownItem] = Field(
        default_factory=list, description="Bottle distribution by producing country."
    )
    diversification_by_appellation: list[CellarBreakdownItem] = Field(
        default_factory=list, description="Bottle distribution by appellation / D.O."
    )
    diversification_by_type: list[CellarBreakdownItem] = Field(
        default_factory=list,
        description="Bottle distribution by wine type (including Vermouth).",
    )
    drinking_window_alerts: list[DrinkingWindowAlert] = Field(
        default_factory=list,
        description="Drinking window alerts ordered by urgency (amber -> gold -> green).",
    )


class CourseInput(BaseModel):
    """Single course selection in a flexible 3-to-7 course evening menu."""

    course_type: str = Field(
        default="Principal",
        min_length=1,
        description=(
            "Course stage type (e.g. Aperitivo, Entrante, Pescado / Marisco, "
            "Pasta / Arroz, Principal, Quesos, Postre)."
        ),
    )
    dish_id: str = Field(
        ...,
        min_length=1,
        description="Dish identifier slug from the gastronomic catalog.",
    )


class CourseGroupInput(BaseModel):
    """Group of evening courses sharing a single recommended wine bottle."""

    group_label: str | None = Field(
        default=None,
        description="Optional editorial label for this shared wine stage.",
    )
    course_indices: list[int] | None = Field(
        default=None,
        min_length=1,
        description="0-based indices referencing courses in EveningMenuRequest.courses.",
    )
    courses: list[CourseInput] | None = Field(
        default=None,
        min_length=1,
        description="Inline course list when defining groups without top-level courses.",
    )

    @model_validator(mode="after")
    def validate_group_spec(self) -> "CourseGroupInput":
        """Ensure either course_indices or inline courses are provided."""
        if self.course_indices is None and self.courses is None:
            raise ValueError(
                "CourseGroupInput requires either 'course_indices' or 'courses'."
            )
        return self


class EveningCoursePairing(BaseModel):
    """Pairing details for a single course in the evening progression."""

    course_number: int = Field(
        ..., ge=1, le=7, description="Course sequence index (1 to 7)."
    )
    course_type: str = Field(
        default="Principal",
        description="Selected culinary stage type for this course.",
    )
    course_title: str = Field(..., description="Human-readable course stage label.")
    dish: Dish = Field(..., description="Selected dish for this course.")
    wine: WineProfile = Field(..., description="Recommended wine for this course.")
    compatibility_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Sensory compatibility score (0-100%).",
    )
    fridge_tip: str = Field(
        ...,
        description="Plain-language refrigerator/temperature timing tip without jargon.",
    )
    uncork_tip: str = Field(
        ...,
        description="Plain-language uncorking and aeration tip without jargon.",
    )
    vintage_semaphore: str = Field(
        ..., description="Semaphore status code: 'green', 'amber', or 'gold'."
    )
    vintage_status_label: str = Field(
        ..., description="Plain-language vintage peak window label."
    )
    sommelier_note: str = Field(
        ..., description="Course-specific pairing and progression note."
    )
    group_id: str = Field(
        default="",
        description="Identifier of the shared bottle group for this course.",
    )
    group_label: str = Field(
        default="",
        description="Display label of the bottle group.",
    )
    shared_with_courses: list[int] = Field(
        default_factory=list,
        description="1-based course numbers sharing this bottle.",
    )


class EveningBottleGroup(BaseModel):
    """Single recommended wine bottle accompanying one or more grouped courses."""

    group_id: str = Field(..., description="Unique bottle group identifier.")
    group_label: str = Field(..., description="Editorial stage label for this bottle.")
    course_numbers: list[int] = Field(
        ..., min_length=1, description="1-based course numbers served by this bottle."
    )
    course_titles: list[str] = Field(
        ..., min_length=1, description="Course titles accompanied by this bottle."
    )
    dish_names: list[str] = Field(
        ..., min_length=1, description="Dish names accompanied by this bottle."
    )
    wine: WineProfile = Field(
        ..., description="Recommended wine for this bottle group."
    )
    compatibility_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Compatibility score against the blended sensory profile.",
    )
    blended_sensory: SensoryRadar = Field(
        ..., description="Blended 5D sensory profile across all grouped dishes."
    )
    fridge_tip: str = Field(..., description="Plain-language refrigeration tip.")
    uncork_tip: str = Field(..., description="Plain-language uncorking tip.")
    vintage_semaphore: str = Field(..., description="Semaphore status code.")
    vintage_status_label: str = Field(..., description="Vintage window label.")
    sommelier_note: str = Field(..., description="Bottle-level pairing rationale.")


class EveningMenuRequest(BaseModel):
    """Incoming request to plan a flexible 3-to-7 course evening wine progression."""

    occasion: str = Field(
        default="Cena Romántica",
        min_length=1,
        description=(
            "Selected occasion (e.g. Cena Romántica, Barbacoa con Amigos, "
            "Comida Familiar de Domingo, Tardeo & Tapas Gourmet)."
        ),
    )
    courses: list[CourseInput] | None = Field(
        default=None,
        min_length=3,
        max_length=7,
        description="Flexible ordered list of 3 to 7 courses with type and dish ID.",
    )
    course_groups: list[CourseGroupInput] | None = Field(
        default=None,
        min_length=1,
        max_length=7,
        description=(
            "Optional grouping definitions sharing one wine bottle per group of courses."
        ),
    )
    starter_dish_id: str | None = Field(
        default=None,
        min_length=1,
        description="Legacy first course (starter/tapas) dish ID.",
    )
    main_dish_id: str | None = Field(
        default=None,
        min_length=1,
        description="Legacy second course (main) dish ID.",
    )
    dessert_dish_id: str | None = Field(
        default=None,
        min_length=1,
        description="Legacy third course (dessert/cheese) dish ID.",
    )
    total_budget_eur: float = Field(
        default=90.0,
        gt=0.0,
        description="Total combined budget in EUR for the evening menu plan.",
    )
    preferred_appellation: str | None = Field(
        default=None,
        min_length=1,
        description=(
            "Optional appellation/D.O. filter restricting recommended bottles "
            "to a single wine region."
        ),
    )
    forced_wine_id: str | None = Field(
        default=None,
        min_length=1,
        description=(
            "Optional catalog wine ID that must be included in the evening menu."
        ),
    )
    forced_wine_course_index: int | None = Field(
        default=None,
        ge=0,
        le=6,
        description=(
            "Optional 0-based course index where 'forced_wine_id' must be served. "
            "When omitted, the planner places the forced wine in its best-matching bottle group."
        ),
    )
    user_id: str = Field(
        default="sommelier",
        min_length=1,
        max_length=128,
        description="Cellar owner identifier for soft sensory feedback bias.",
    )

    def _has_valid_inline_groups(self) -> bool:
        """Check whether inline course_groups provide 3 to 7 dishes without top-level courses."""
        if self.course_groups is None:
            return False
        if not all(g.courses is not None for g in self.course_groups):
            return False
        total = sum(len(g.courses) for g in self.course_groups if g.courses)
        return 3 <= total <= 7

    @model_validator(mode="after")
    def validate_course_definition(self) -> "EveningMenuRequest":
        """Validate flexible courses, grouped courses, legacy input, and forced wine."""
        if self.courses is not None:
            self._validate_group_indices(len(self.courses))
            self._validate_forced_wine_options(len(self.courses))
            return self
        if self.course_groups is not None:
            if self._has_valid_inline_groups():
                total = sum(len(g.courses) for g in self.course_groups if g.courses)
                self._validate_forced_wine_options(total)
                return self
            raise ValueError(
                "Inline 'course_groups' without 'courses' must provide 'courses' "
                "in every group totaling 3 to 7 dishes."
            )
        if self.starter_dish_id and self.main_dish_id and self.dessert_dish_id:
            self._validate_forced_wine_options(3)
            return self
        raise ValueError(
            "Provide either 'courses' (3 to 7 items), 'course_groups', or all three "
            "legacy fields ('starter_dish_id', 'main_dish_id', 'dessert_dish_id')."
        )

    def _validate_forced_wine_options(self, course_count: int) -> None:
        """Validate optional forced wine index bounds and pairing dependency."""
        if self.forced_wine_course_index is None:
            return
        if not self.forced_wine_id:
            raise ValueError(
                "'forced_wine_course_index' requires 'forced_wine_id' to be set."
            )
        if self.forced_wine_course_index >= course_count:
            raise ValueError(
                f"'forced_wine_course_index' {self.forced_wine_course_index} "
                f"out of range for {course_count} courses."
            )

    def _validate_group_indices(self, course_count: int) -> None:
        """Ensure course_groups indices stay within range and do not overlap."""
        if self.course_groups is None:
            return
        seen: set[int] = set()
        for grp in self.course_groups:
            if grp.course_indices is None:
                raise ValueError(
                    "Each CourseGroupInput must specify 'course_indices' when "
                    "'courses' is provided."
                )
            for idx in grp.course_indices:
                if idx < 0 or idx >= course_count:
                    raise ValueError(
                        f"Course group index {idx} out of range for {course_count} courses."
                    )
                if idx in seen:
                    raise ValueError(
                        f"Course index {idx} cannot belong to multiple bottle groups."
                    )
                seen.add(idx)

    def resolved_courses(self) -> list[CourseInput]:
        """Return normalized list of CourseInput items from flexible, grouped, or legacy input."""
        if self.courses is not None:
            return list(self.courses)
        if self.course_groups is not None:
            flattened: list[CourseInput] = []
            for grp in self.course_groups:
                if grp.courses is not None:
                    flattened.extend(grp.courses)
            return flattened
        return [
            CourseInput(course_type="Entrante", dish_id=str(self.starter_dish_id)),
            CourseInput(course_type="Principal", dish_id=str(self.main_dish_id)),
            CourseInput(course_type="Postre", dish_id=str(self.dessert_dish_id)),
        ]

    def resolved_groups(self) -> list[tuple[str | None, list[int]]]:
        """Return ordered (group_label, 0-based course indices) spanning all courses."""
        courses = self.resolved_courses()
        if self.course_groups is None:
            return [(None, [idx]) for idx in range(len(courses))]
        if self.courses is None:
            return self._resolved_inline_groups()
        return self._resolved_indexed_groups(len(courses))

    def _resolved_inline_groups(self) -> list[tuple[str | None, list[int]]]:
        """Build index ranges for inline course_groups definitions."""
        groups: list[tuple[str | None, list[int]]] = []
        cursor = 0
        for grp in self.course_groups or []:
            count = len(grp.courses or [])
            indices = list(range(cursor, cursor + count))
            groups.append((grp.group_label, indices))
            cursor += count
        return groups

    def _resolved_indexed_groups(
        self, course_count: int
    ) -> list[tuple[str | None, list[int]]]:
        """Merge explicit course_indices groups with singleton ungrouped courses."""
        index_to_group: dict[int, tuple[str | None, list[int]]] = {}
        for grp in self.course_groups or []:
            ordered_idx = sorted(grp.course_indices or [])
            entry = (grp.group_label, ordered_idx)
            for idx in ordered_idx:
                index_to_group[idx] = entry

        groups: list[tuple[str | None, list[int]]] = []
        visited: set[int] = set()
        for idx in range(course_count):
            if idx in visited:
                continue
            if idx in index_to_group:
                label, indices = index_to_group[idx]
                visited.update(indices)
                groups.append((label, indices))
            else:
                visited.add(idx)
                groups.append((None, [idx]))
        return groups


class EveningMenuPlan(BaseModel):
    """Structured 3-to-7 course evening sommelier menu plan and tasting guide."""

    occasion: str = Field(..., description="Evening occasion title.")
    occasion_ambience_tip: str = Field(
        ..., description="Sommelier atmosphere and glassware preparation tip."
    )
    total_budget_eur: float = Field(..., description="Requested total budget in EUR.")
    total_price_eur: float = Field(
        ..., description="Actual combined price of the recommended bottles."
    )
    total_bottles: int = Field(
        default=3,
        ge=1,
        description="Total number of unique bottles recommended for the evening.",
    )
    average_compatibility_score: float = Field(
        ..., description="Average sensory affinity across all courses."
    )
    progression_valid: bool = Field(
        default=True,
        description=(
            "Whether the selection satisfies light-to-full sommelier progression."
        ),
    )
    progression_summary: str = Field(
        ..., description="Plain-language explanation of the multi-course progression."
    )
    courses: list[EveningCoursePairing] = Field(
        ...,
        min_length=3,
        max_length=7,
        description="Ordered 3-to-7 course wine progression.",
    )
    bottle_groups: list[EveningBottleGroup] = Field(
        default_factory=list,
        description="Unique bottle progression (1 entry per course or grouped courses).",
    )
    printable_card_title: str = Field(
        ..., description="Editorial title for the printable guest menu card."
    )
    applied_appellation: str | None = Field(
        default=None,
        description="Applied regional D.O./appellation filter, when requested.",
    )
    forced_wine_id: str | None = Field(
        default=None,
        description="Catalog wine ID explicitly forced into this menu plan, when requested.",
    )
    sensory_bias_applied: bool = Field(
        default=False,
        description="True when user cellar ratings gently nudged wine selection.",
    )
