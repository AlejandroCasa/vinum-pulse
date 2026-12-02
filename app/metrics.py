"""Deterministic Prometheus 0.0.4 text-format telemetry for Vinum Pulse."""

from __future__ import annotations

from collections import Counter
from threading import Lock
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.sommelier import SommelierEngine


def _escape_label_value(value: str) -> str:
    """Escape backslashes, quotes, and newlines for Prometheus label values."""
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _format_labels(labels: dict[str, str]) -> str:
    """Format a deterministic sorted Prometheus label set."""
    if not labels:
        return ""
    pairs = [
        f'{key}="{_escape_label_value(val)}"' for key, val in sorted(labels.items())
    ]
    return "{" + ",".join(pairs) + "}"


class MetricsRegistry:
    """Thread-safe in-memory Prometheus metrics collector."""

    def __init__(self) -> None:
        """Initialize counters and score accumulators."""
        self._lock = Lock()
        self._pairing_queries: Counter[tuple[str, str]] = Counter()
        self._pairing_score_sum: float = 0.0
        self._pairing_score_count: int = 0
        self._menu_plans: Counter[tuple[str, int, int]] = Counter()
        self._wines_created: int = 0

    def reset(self) -> None:
        """Reset all mutable counters (primarily for test isolation)."""
        with self._lock:
            self._pairing_queries.clear()
            self._pairing_score_sum = 0.0
            self._pairing_score_count = 0
            self._menu_plans.clear()
            self._wines_created = 0

    def record_pairing(
        self, appellation: str, country: str, compatibility_score: float
    ) -> None:
        """Record a successful dish-to-wine pairing query and its compatibility."""
        with self._lock:
            self._pairing_queries[(appellation, country)] += 1
            self._pairing_score_sum += float(compatibility_score)
            self._pairing_score_count += 1

    def record_menu_plan(self, occasion: str, courses: int, groups: int) -> None:
        """Record an evening menu plan request by occasion, courses, and groups."""
        with self._lock:
            self._menu_plans[(occasion, courses, groups)] += 1

    def record_wine_created(self) -> None:
        """Increment counter for manually added global catalog wines."""
        with self._lock:
            self._wines_created += 1

    def render_prometheus(self, sommelier: SommelierEngine) -> str:
        """Render all live gauges and counters in Prometheus 0.0.4 text format."""
        wines = sommelier.get_wines(limit=1000)
        regions = sommelier.get_regions()
        analytics = sommelier.get_cellar_analytics()

        country_counts: Counter[str] = Counter(w.country for w in wines)

        with self._lock:
            pairing_snapshot = dict(self._pairing_queries)
            score_sum = self._pairing_score_sum
            score_count = self._pairing_score_count
            menu_snapshot = dict(self._menu_plans)
            wines_created = self._wines_created

        lines: list[str] = [
            "# HELP vinum_pulse_catalog_wines_total Cataloged wines by country.",
            "# TYPE vinum_pulse_catalog_wines_total gauge",
        ]
        for country, count in sorted(country_counts.items()):
            lbl = _format_labels({"country": country})
            lines.append(f"vinum_pulse_catalog_wines_total{lbl} {count}")

        lines.extend(
            [
                "# HELP vinum_pulse_catalog_regions_total Cataloged wine appellations.",
                "# TYPE vinum_pulse_catalog_regions_total gauge",
                f"vinum_pulse_catalog_regions_total {len(regions)}",
                "# HELP vinum_pulse_wines_created_total Manual catalog wines created.",
                "# TYPE vinum_pulse_wines_created_total counter",
                f"vinum_pulse_wines_created_total {wines_created}",
                (
                    "# HELP vinum_pulse_pairing_queries_total "
                    "Pairing queries by appellation and country."
                ),
                "# TYPE vinum_pulse_pairing_queries_total counter",
            ]
        )
        for (appellation, country), count in sorted(pairing_snapshot.items()):
            lbl = _format_labels({"appellation": appellation, "country": country})
            lines.append(f"vinum_pulse_pairing_queries_total{lbl} {count}")

        lines.extend(
            [
                (
                    "# HELP vinum_pulse_pairing_compatibility_score_sum "
                    "Sum of pairing compatibility scores."
                ),
                "# TYPE vinum_pulse_pairing_compatibility_score_sum counter",
                f"vinum_pulse_pairing_compatibility_score_sum {score_sum:.2f}",
                (
                    "# HELP vinum_pulse_pairing_compatibility_score_count "
                    "Number of scored pairing responses."
                ),
                "# TYPE vinum_pulse_pairing_compatibility_score_count counter",
                f"vinum_pulse_pairing_compatibility_score_count {score_count}",
                (
                    "# HELP vinum_pulse_menu_plans_total "
                    "Evening menu plans by occasion, courses, and bottle groups."
                ),
                "# TYPE vinum_pulse_menu_plans_total counter",
            ]
        )
        for (occasion, courses, groups), count in sorted(menu_snapshot.items()):
            lbl = _format_labels(
                {
                    "courses": str(courses),
                    "groups": str(groups),
                    "occasion": occasion,
                }
            )
            lines.append(f"vinum_pulse_menu_plans_total{lbl} {count}")

        mkt_val = f"{analytics.total_market_value_eur:.2f}"
        acq_val = f"{analytics.total_acquisition_cost_eur:.2f}"
        lines.extend(
            [
                (
                    "# HELP vinum_pulse_cellar_bottles_total "
                    "Total bottles stored in personal cellar."
                ),
                "# TYPE vinum_pulse_cellar_bottles_total gauge",
                f"vinum_pulse_cellar_bottles_total {analytics.total_bottles}",
                (
                    "# HELP vinum_pulse_cellar_unique_labels "
                    "Distinct wine entries in personal cellar."
                ),
                "# TYPE vinum_pulse_cellar_unique_labels gauge",
                f"vinum_pulse_cellar_unique_labels {analytics.unique_labels}",
                (
                    "# HELP vinum_pulse_cellar_market_value_eur "
                    "Estimated market value of cellar in EUR."
                ),
                "# TYPE vinum_pulse_cellar_market_value_eur gauge",
                f"vinum_pulse_cellar_market_value_eur {mkt_val}",
                (
                    "# HELP vinum_pulse_cellar_acquisition_cost_eur "
                    "Total acquisition cost of cellar in EUR."
                ),
                "# TYPE vinum_pulse_cellar_acquisition_cost_eur gauge",
                f"vinum_pulse_cellar_acquisition_cost_eur {acq_val}",
            ]
        )
        return "\n".join(lines) + "\n"


metrics_registry = MetricsRegistry()
