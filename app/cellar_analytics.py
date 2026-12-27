"""Cellar valuation, diversification, and drinking-window analytics engine."""

from __future__ import annotations

import math
from typing import Literal

from app.gastronomy_bridge import build_triad_dinner_links
from app.schemas import (
    CellarAnalyticsResponse,
    CellarBreakdownItem,
    CellarItem,
    Dish,
    DrinkingWindowAlert,
    WineProfile,
)

_SEMAPHORE_PRIORITY: dict[str, int] = {"amber": 0, "gold": 1, "green": 2}


def classify_drinking_window(
    wine: WineProfile | None, current_year: int = 2026
) -> tuple[Literal["amber", "gold", "green"], int, int, str]:
    """Compute urgency semaphore, remaining years, peak end year, and label."""
    if wine is None:
        return "green", 5, current_year + 5, "Ventana estimada · Listo para disfrutar"

    peak_end = wine.vintage + wine.aging_potential_years
    years_remaining = peak_end - current_year

    if years_remaining <= 2:
        if years_remaining < 0:
            label = f"Ventana superada ({wine.vintage}-{peak_end}) · Abrir pronto"
        elif years_remaining == 0:
            label = f"Último año óptimo ({peak_end}) · Descorche prioritario"
        else:
            label = (
                f"Recta final de consumo · {years_remaining} "
                f"{'año' if years_remaining == 1 else 'años'} (hasta {peak_end})"
            )
        return "amber", years_remaining, peak_end, label

    if wine.aging_potential_years >= 15:
        return (
            "gold",
            years_remaining,
            peak_end,
            f"Gran Reserva / Guarda noble · ventana {wine.vintage + 2}-{peak_end}",
        )

    return (
        "green",
        years_remaining,
        peak_end,
        f"En su cumbre hoy · ventana óptima {wine.vintage}-{peak_end}",
    )


def _accumulate_bucket(
    buckets: dict[str, tuple[int, float]],
    key: str,
    bottles: int,
    market_value: float,
) -> None:
    """Add bottle count and market valuation into an aggregation dictionary."""
    prev_bottles, prev_value = buckets.get(key, (0, 0.0))
    buckets[key] = (prev_bottles + bottles, prev_value + market_value)


def _finalize_breakdown(
    buckets: dict[str, tuple[int, float]], total_bottles: int
) -> list[CellarBreakdownItem]:
    """Convert aggregated counts/values into sorted CellarBreakdownItem models."""
    items = [
        CellarBreakdownItem(
            name=key,
            bottles=count,
            market_value_eur=round(val, 2),
            share_pct=(
                round((count / total_bottles) * 100.0, 1) if total_bottles > 0 else 0.0
            ),
        )
        for key, (count, val) in buckets.items()
    ]
    items.sort(key=lambda item: (-item.bottles, -item.market_value_eur, item.name))
    return items


def _resolve_item_prices(item: CellarItem) -> tuple[float, float]:
    """Return (acquisition_unit_price, market_unit_price) for a cellar item."""
    wine = item.wine
    market_unit = wine.price_eur if wine is not None else item.purchase_price_eur
    acq_unit = item.purchase_price_eur if item.purchase_price_eur > 0.0 else market_unit
    return acq_unit, market_unit


def _find_best_dish_for_wine(
    wine: WineProfile | None, dishes: list[Dish] | None
) -> tuple[str | None, str | None]:
    """Select the closest catalog dish for a bottle using 5D Euclidean distance."""
    if wine is None or not dishes:
        return None, None
    best_dish = min(
        dishes,
        key=lambda d: math.sqrt(
            (wine.sensory.body - d.target_sensory.body) ** 2
            + (wine.sensory.acidity - d.target_sensory.acidity) ** 2
            + (wine.sensory.tannins - d.target_sensory.tannins) ** 2
            + (wine.sensory.fruit - d.target_sensory.fruit) ** 2
            + (wine.sensory.oak - d.target_sensory.oak) ** 2
        ),
    )
    return best_dish.id, best_dish.name


def _build_window_alert(
    item: CellarItem,
    current_year: int,
    user_id: str,
    dishes: list[Dish] | None,
    mise_en_place_base_url: str,
    larder_ledger_base_url: str,
) -> DrinkingWindowAlert:
    """Create a DrinkingWindowAlert enriched with Triad dinner bridge links."""
    wine = item.wine
    wine_type = str(wine.wine_type.value) if wine is not None else "Red"
    semaphore, years_remaining, peak_end, window_label = classify_drinking_window(
        wine, current_year=current_year
    )
    dish_id, dish_name = _find_best_dish_for_wine(wine, dishes)
    links = build_triad_dinner_links(
        mise_en_place_base_url=mise_en_place_base_url,
        larder_ledger_base_url=larder_ledger_base_url,
        wine_id=item.wine_id,
        wine_type=wine_type,
        user_id=user_id,
    )
    return DrinkingWindowAlert(
        item_id=item.id,
        wine_id=item.wine_id,
        wine_name=wine.name if wine is not None else item.wine_id,
        winery=wine.winery if wine is not None else "Bodega registrada",
        appellation=wine.appellation if wine is not None else "Sin D.O.",
        vintage=wine.vintage if wine is not None else current_year,
        quantity=item.quantity,
        storage_location=item.storage_location,
        semaphore=semaphore,
        years_remaining=years_remaining,
        peak_end_year=peak_end,
        window_label=window_label,
        wine_type=wine_type,
        suggested_dish_id=dish_id,
        suggested_dish_name=dish_name,
        mise_en_place_url=links.get("mise_en_place_url"),
        larder_ledger_url=links.get("larder_ledger_url"),
        larder_zero_waste_api_url=links.get("larder_zero_waste_api_url"),
    )


def compute_cellar_analytics(
    items: list[CellarItem],
    user_id: str = "sommelier",
    current_year: int = 2026,
    dishes: list[Dish] | None = None,
    mise_en_place_base_url: str = "",
    larder_ledger_base_url: str = "",
) -> CellarAnalyticsResponse:
    """Compute cellar valuation, diversification splits, and sorted alerts."""
    total_bottles = 0
    total_acq = 0.0
    total_mkt = 0.0

    by_country: dict[str, tuple[int, float]] = {}
    by_appellation: dict[str, tuple[int, float]] = {}
    by_type: dict[str, tuple[int, float]] = {}
    alerts: list[DrinkingWindowAlert] = []

    for item in items:
        qty = item.quantity
        acq_unit, mkt_unit = _resolve_item_prices(item)
        item_mkt = qty * mkt_unit
        total_bottles += qty
        total_acq += qty * acq_unit
        total_mkt += item_mkt

        wine = item.wine
        country = wine.country if wine is not None else "Otros"
        appellation = wine.appellation if wine is not None else "Sin D.O."
        wine_type = str(wine.wine_type.value) if wine is not None else "Red"

        _accumulate_bucket(by_country, country, qty, item_mkt)
        _accumulate_bucket(by_appellation, appellation, qty, item_mkt)
        _accumulate_bucket(by_type, wine_type, qty, item_mkt)
        alerts.append(
            _build_window_alert(
                item,
                current_year=current_year,
                user_id=user_id,
                dishes=dishes,
                mise_en_place_base_url=mise_en_place_base_url,
                larder_ledger_base_url=larder_ledger_base_url,
            )
        )

    alerts.sort(
        key=lambda a: (
            _SEMAPHORE_PRIORITY[a.semaphore],
            a.years_remaining,
            a.wine_name,
        )
    )

    acq_rounded = round(total_acq, 2)
    mkt_rounded = round(total_mkt, 2)
    gain_eur = round(mkt_rounded - acq_rounded, 2)
    gain_pct = round((gain_eur / acq_rounded) * 100.0, 2) if acq_rounded > 0 else 0.0
    avg_bottle = round(mkt_rounded / total_bottles, 2) if total_bottles > 0 else 0.0

    return CellarAnalyticsResponse(
        user_id=user_id,
        total_bottles=total_bottles,
        unique_labels=len(items),
        total_acquisition_cost_eur=acq_rounded,
        total_market_value_eur=mkt_rounded,
        unrealized_gain_eur=gain_eur,
        unrealized_gain_pct=gain_pct,
        average_bottle_value_eur=avg_bottle,
        diversification_by_country=_finalize_breakdown(by_country, total_bottles),
        diversification_by_appellation=_finalize_breakdown(
            by_appellation, total_bottles
        ),
        diversification_by_type=_finalize_breakdown(by_type, total_bottles),
        drinking_window_alerts=alerts,
    )
