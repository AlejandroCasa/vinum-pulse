"""FastAPI web service, Sommelier API, and interactive sensory dashboard."""

from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, File, HTTPException, Query, Request, UploadFile, status
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

from app.catalog import CURATED_DISHES, CURATED_WINES
from app.cellar_export import (
    build_cellar_csv_backup,
    build_cellar_json_backup,
    parse_cellar_csv_backup,
)
from app.database import SessionLocal, engine, settings
from app.gastronomy_bridge import GastronomyPostgresBridge
from app.label_scanner import (
    LabelScannerError,
    LabelScannerUnavailableError,
    VisionLabelProvider,
    build_label_scan_response,
    build_vision_provider,
    validate_and_sanitize_label_upload,
)
from app.metrics import metrics_registry
from app.schemas import (
    CellarAnalyticsResponse,
    CellarConsumeRequest,
    CellarConsumeResponse,
    CellarCreateRequest,
    CellarImportRequest,
    CellarImportResponse,
    CellarItem,
    CellarUpdateRequest,
    Dish,
    DishPairingRequest,
    EveningMenuPlan,
    EveningMenuRequest,
    GeoJsonFeatureCollection,
    LabelScanResponse,
    PairingRecommendation,
    RegionSummary,
    WineCreateRequest,
    WineProfile,
    WineType,
)
from app.security import (
    MAX_LABEL_REQUEST_BYTES,
    BodySizeLimitMiddleware,
    RateLimitMiddleware,
    SecurityHeadersMiddleware,
    TokenBucketRateLimiter,
)
from app.sommelier import (
    CellarNotFoundError,
    InsufficientCellarStockError,
    SommelierEngine,
    init_db,
)
from app.ui import render_dashboard_html

app = FastAPI(
    title="Vinum Pulse",
    description=(
        "European Real-Time Sommelier Radar, Dynamic Geo-Atlas (250 Wines & Vermouths, "
        "4 Countries), Gastronomic Pairing Engine, Flexible Evening Menu Planner, "
        "and Cellar Analytics Platform."
    ),
    version="1.0.0-rc1",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

rate_limiter = TokenBucketRateLimiter(
    capacity=settings.rate_limit_capacity,
    refill_per_sec=settings.rate_limit_refill_per_sec,
    enabled=settings.rate_limit_enabled,
)

# Register perimeter security middlewares (outermost runs first)
app.add_middleware(RateLimitMiddleware, limiter=rate_limiter)
app.add_middleware(
    BodySizeLimitMiddleware,
    max_body_bytes=settings.max_body_bytes,
    path_max_body_bytes={("POST", "/api/v1/wines/scan-label"): MAX_LABEL_REQUEST_BYTES},
)
app.add_middleware(SecurityHeadersMiddleware)
app.state.vision_provider = None

init_db(engine, SessionLocal)
gastronomy_bridge = GastronomyPostgresBridge(
    pg_url=settings.gastronomy_pg_url,
    mise_en_place_base_url=settings.mise_en_place_base_url,
)
if gastronomy_bridge.enabled:
    gastronomy_bridge.sync_catalog(CURATED_WINES, CURATED_DISHES)
    gastronomy_bridge.sync_recipes_as_dishes()
sommelier = SommelierEngine(
    session_factory=SessionLocal,
    gastronomy_bridge=gastronomy_bridge,
    mise_en_place_base_url=settings.mise_en_place_base_url,
    larder_ledger_base_url=settings.larder_ledger_base_url,
)


@app.get("/healthz", tags=["Health"])
def health_check() -> dict[str, str]:
    """Health check endpoint for Kubernetes liveness and readiness probes."""
    return {"status": "ok"}


@app.get("/metrics", tags=["Observability"], include_in_schema=True)
def prometheus_metrics() -> PlainTextResponse:
    """Expose deterministic Prometheus 0.0.4 metrics for sommelier and cellar state."""
    payload = metrics_registry.render_prometheus(sommelier)
    return PlainTextResponse(
        content=payload,
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@app.get("/api/v1/wines", response_model=list[WineProfile], tags=["Catalog"])
def list_wines(
    appellation: str | None = Query(
        default=None, description="Filter by Designation of Origin"
    ),
    country: str | None = Query(
        default=None,
        description="Filter by country (España, Francia, Italia, Inglaterra)",
    ),
    wine_type: WineType | None = Query(
        default=None, description="Filter by wine type (Red, White, etc.)"
    ),
    max_price: float | None = Query(
        default=None, gt=0, description="Maximum bottle price in EUR"
    ),
    q: str | None = Query(
        default=None,
        description="Search by wine name, winery, appellation, or country",
    ),
    limit: int = Query(
        default=500, ge=1, le=1000, description="Maximum number of items to return"
    ),
    offset: int = Query(
        default=0, ge=0, description="Number of items to skip for pagination"
    ),
) -> list[WineProfile]:
    """Return cataloged wines with optional filtering and pagination."""
    return sommelier.get_wines(
        appellation=appellation,
        country=country,
        wine_type=wine_type,
        max_price=max_price,
        q=q,
        limit=limit,
        offset=offset,
    )


@app.post(
    "/api/v1/wines",
    response_model=WineProfile,
    status_code=status.HTTP_201_CREATED,
    tags=["Catalog"],
)
def create_wine(payload: WineCreateRequest) -> WineProfile:
    """Register a wine in the global catalog with deterministic 5D analysis."""
    try:
        created = sommelier.create_wine(payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc
    metrics_registry.record_wine_created()
    return created


@app.post(
    "/api/v1/wines/scan-label",
    response_model=LabelScanResponse,
    tags=["Catalog"],
)
async def scan_wine_label(
    request: Request,
    file: UploadFile = File(...),
) -> LabelScanResponse:
    """Validate, sanitize (EXIF strip + WebP), and analyze a wine label photo."""
    webp_bytes = await validate_and_sanitize_label_upload(
        file, max_bytes=settings.max_label_upload_bytes
    )
    provider: VisionLabelProvider = getattr(
        request.app.state, "vision_provider", None
    ) or build_vision_provider(settings)
    try:
        extracted = provider.extract_label(
            webp_bytes, filename_hint=file.filename or ""
        )
    except LabelScannerUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except LabelScannerError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
    return build_label_scan_response(
        extracted=extracted,
        sanitized_size_bytes=len(webp_bytes),
        wines=sommelier.get_wines(limit=1000),
    )


@app.get("/api/v1/dishes", response_model=list[Dish], tags=["Catalog"])
def list_dishes(
    category: str | None = Query(
        default=None, description="Filter by culinary category"
    ),
    q: str | None = Query(
        default=None, description="Search by dish name or description"
    ),
    limit: int = Query(
        default=500, ge=1, le=1000, description="Maximum number of items to return"
    ),
    offset: int = Query(
        default=0, ge=0, description="Number of items to skip for pagination"
    ),
) -> list[Dish]:
    """Return cataloged dishes with optional filtering and pagination."""
    return sommelier.get_dishes(category=category, q=q, limit=limit, offset=offset)


@app.get("/api/v1/regions", response_model=list[RegionSummary], tags=["Catalog"])
def list_regions(
    country: str | None = Query(
        default=None,
        description="Optional country filter (España, Francia, Italia, Inglaterra)",
    ),
) -> list[RegionSummary]:
    """Return list of featured European wine regions and wine counts."""
    return sommelier.get_regions(country=country)


@app.get(
    "/api/v1/atlas/geojson",
    response_model=GeoJsonFeatureCollection,
    tags=["Atlas"],
)
def get_atlas_geojson(
    layer: str = Query(
        default="wineries",
        description=(
            "Feature layer: 'wineries' (250 curated wineries across 35 appellations), "
            "'regions' (35 European region centroids), or 'all' (both)."
        ),
    ),
    country: str | None = Query(
        default=None,
        description="Optional country filter (España, Francia, Italia, Inglaterra)",
    ),
    wine_type: WineType | None = Query(
        default=None,
        description=(
            "Optional wine type filter "
            "(Red, White, Sparkling, Rose, Fortified, Vermouth)"
        ),
    ),
) -> GeoJsonFeatureCollection:
    """Return deterministic GeoJSON FeatureCollection of wine regions/wineries."""
    return sommelier.get_atlas_geojson(
        layer=layer, country=country, wine_type=wine_type
    )


@app.post(
    "/api/v1/pairings/recommend",
    response_model=PairingRecommendation,
    tags=["Pairing Engine"],
)
def recommend_pairing(request: DishPairingRequest) -> PairingRecommendation:
    """Evaluate multi-vector sensory similarity and recommend optimal pairings."""
    dish = sommelier.get_dish_by_id(request.dish_id)
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dish '{request.dish_id}' not found in gastronomic catalog.",
        )
    try:
        recommendation = sommelier.recommend_pairing(request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    metrics_registry.record_pairing(
        appellation=recommendation.primary_wine.appellation,
        country=recommendation.primary_wine.country,
        compatibility_score=recommendation.compatibility_score,
    )
    return recommendation


@app.post(
    "/api/v1/pairings/menu-plan",
    response_model=EveningMenuPlan,
    tags=["Pairing Engine"],
)
def plan_evening_menu(request: EveningMenuRequest) -> EveningMenuPlan:
    """Design a 3-to-7 course evening wine progression within a global budget."""
    try:
        plan = sommelier.plan_evening_menu(request)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    metrics_registry.record_menu_plan(
        occasion=plan.occasion,
        courses=len(plan.courses),
        groups=len(plan.bottle_groups) if plan.bottle_groups else plan.total_bottles,
    )
    return plan


# --- Personal Cellar Endpoints ---


@app.get("/api/v1/cellar", response_model=list[CellarItem], tags=["Cellar"])
def list_cellar(user_id: str = "sommelier") -> list[CellarItem]:
    """Retrieve all bottles stored in user's personal cellar."""
    return sommelier.get_cellar(user_id=user_id)


@app.get(
    "/api/v1/cellar/analytics",
    response_model=CellarAnalyticsResponse,
    tags=["Cellar"],
)
def get_cellar_analytics(user_id: str = "sommelier") -> CellarAnalyticsResponse:
    """Compute cellar valuation, diversification, and drinking-window alerts."""
    return sommelier.get_cellar_analytics(user_id=user_id)


@app.get("/api/v1/cellar/export", tags=["Cellar"])
def export_cellar_backup(
    format: Literal["json", "csv"] = Query(
        default="json", description="Export format: 'json' or 'csv'."
    ),
    user_id: str = "sommelier",
) -> Response:
    """Export personal cellar inventory and tasting notes as JSON or CSV."""
    items = sommelier.get_cellar(user_id=user_id)
    if format == "csv":
        csv_content = build_cellar_csv_backup(items)
        return Response(
            content=csv_content,
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": 'attachment; filename="vinum-pulse-bodega.csv"'
            },
        )
    backup_payload = build_cellar_json_backup(items, user_id=user_id)
    return JSONResponse(
        content=backup_payload,
        headers={
            "Content-Disposition": 'attachment; filename="vinum-pulse-bodega.json"'
        },
    )


@app.post(
    "/api/v1/cellar/import",
    response_model=CellarImportResponse,
    tags=["Cellar"],
)
def import_cellar_backup(
    payload: CellarImportRequest, user_id: str = "sommelier"
) -> CellarImportResponse:
    """Import a portable JSON or CSV backup into the user's personal cellar."""
    try:
        entries = (
            list(payload.items)
            if payload.items is not None
            else parse_cellar_csv_backup(payload.raw_csv or "")
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc
    imported, skipped, current_items = sommelier.import_cellar_items(
        entries, user_id=user_id
    )
    return CellarImportResponse(imported=imported, skipped=skipped, items=current_items)


@app.post("/api/v1/cellar", response_model=CellarItem, tags=["Cellar"])
def add_to_cellar(
    payload: CellarCreateRequest, user_id: str = "sommelier"
) -> CellarItem:
    """Add or increment wine bottles in personal cellar."""
    try:
        return sommelier.add_to_cellar(payload=payload, user_id=user_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@app.patch("/api/v1/cellar/{item_id}", response_model=CellarItem, tags=["Cellar"])
def update_cellar_entry(
    item_id: str,
    payload: CellarUpdateRequest,
    user_id: str = "sommelier",
) -> CellarItem:
    """Update personal 1-5 star rating, tasting notes, or shelf location."""
    try:
        return sommelier.update_cellar_item(
            item_id=item_id, payload=payload, user_id=user_id
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@app.post(
    "/api/v1/cellar/{item_id}/consume",
    response_model=CellarConsumeResponse,
    tags=["Cellar"],
)
def consume_cellar_bottle(
    item_id: str,
    payload: CellarConsumeRequest | None = None,
    user_id: str = "sommelier",
) -> CellarConsumeResponse:
    """Uncork 1+ bottle(s) safely and optionally record tasting feedback."""
    consume_payload = payload or CellarConsumeRequest()
    try:
        return sommelier.consume_cellar_item(
            item_id=item_id, payload=consume_payload, user_id=user_id
        )
    except CellarNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except InsufficientCellarStockError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@app.delete("/api/v1/cellar/{item_id}", tags=["Cellar"])
def remove_from_cellar(
    item_id: str,
    quantity: int = Query(default=1, ge=1),
    user_id: str = "sommelier",
) -> dict[str, Any]:
    """Decrement stock or delete bottle record from personal cellar."""
    try:
        return sommelier.remove_from_cellar(
            item_id=item_id, user_id=user_id, quantity=quantity
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@app.get("/", response_class=HTMLResponse, tags=["Dashboard"])
def get_dashboard() -> HTMLResponse:
    """Serve the interactive single-page sommelier dashboard."""
    wine_count, region_count, country_count = sommelier.get_catalog_stats()
    return HTMLResponse(
        content=render_dashboard_html(
            wine_count=wine_count,
            region_count=region_count,
            country_count=country_count,
        )
    )
