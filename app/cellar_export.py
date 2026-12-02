"""Portable JSON and CSV backup export/import helpers for personal cellar."""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime
from typing import Any

from app.schemas import CellarCreateRequest, CellarItem

CSV_COLUMNS: tuple[str, ...] = (
    "wine_id",
    "wine_name",
    "winery",
    "appellation",
    "vintage",
    "quantity",
    "purchase_price_eur",
    "storage_location",
    "notes",
    "personal_rating",
    "tasting_notes",
)

_FORMULA_PREFIXES: tuple[str, ...] = ("=", "+", "-", "@", "\t", "\r")


def _sanitize_csv_cell(value: str) -> str:
    """Neutralize spreadsheet formula injection prefixes in exported CSV text."""
    if value.startswith(_FORMULA_PREFIXES):
        return f"'{value}"
    return value


def _unsanitize_csv_cell(value: str | None) -> str:
    """Reverse leading apostrophe guard when restoring previously exported CSV."""
    cleaned = (value or "").strip()
    if len(cleaned) > 1 and cleaned.startswith("'") and cleaned[1] in _FORMULA_PREFIXES:
        return cleaned[1:]
    return cleaned


def _wine_display_meta(item: CellarItem) -> tuple[str, str, str, int | None]:
    """Extract wine display metadata from a resolved CellarItem."""
    if item.wine is None:
        return item.wine_id, "", "", None
    return (
        item.wine.name,
        item.wine.winery,
        item.wine.appellation,
        item.wine.vintage,
    )


def _serialize_json_item(item: CellarItem) -> dict[str, Any]:
    """Convert one CellarItem into a portable JSON backup entry."""
    wine_name, winery, appellation, vintage = _wine_display_meta(item)
    return {
        "wine_id": item.wine_id,
        "wine_name": wine_name,
        "winery": winery,
        "appellation": appellation,
        "vintage": vintage,
        "quantity": item.quantity,
        "purchase_price_eur": item.purchase_price_eur,
        "storage_location": item.storage_location,
        "notes": item.notes,
        "personal_rating": item.personal_rating,
        "tasting_notes": item.tasting_notes,
    }


def _serialize_csv_row(item: CellarItem) -> dict[str, Any]:
    """Convert one CellarItem into a formula-safe CSV row mapping."""
    wine_name, winery, appellation, vintage = _wine_display_meta(item)
    rating_str = "" if item.personal_rating is None else str(item.personal_rating)
    vintage_str = "" if vintage is None else str(vintage)
    return {
        "wine_id": _sanitize_csv_cell(item.wine_id),
        "wine_name": _sanitize_csv_cell(wine_name),
        "winery": _sanitize_csv_cell(winery),
        "appellation": _sanitize_csv_cell(appellation),
        "vintage": vintage_str,
        "quantity": item.quantity,
        "purchase_price_eur": f"{item.purchase_price_eur:.2f}",
        "storage_location": _sanitize_csv_cell(item.storage_location),
        "notes": _sanitize_csv_cell(item.notes),
        "personal_rating": rating_str,
        "tasting_notes": _sanitize_csv_cell(item.tasting_notes),
    }


def build_cellar_json_backup(
    items: list[CellarItem], user_id: str = "sommelier"
) -> dict[str, Any]:
    """Serialize personal cellar entries into a portable JSON backup payload."""
    exported_items = [_serialize_json_item(item) for item in items]
    return {
        "schema": "vinum-pulse-cellar-backup-v1",
        "exported_at": datetime.now(UTC).isoformat(),
        "user_id": user_id,
        "total_entries": len(exported_items),
        "items": exported_items,
    }


def build_cellar_csv_backup(items: list[CellarItem]) -> str:
    """Serialize personal cellar entries into RFC 4180 CSV text."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(CSV_COLUMNS), lineterminator="\n")
    writer.writeheader()
    for item in items:
        writer.writerow(_serialize_csv_row(item))
    return buffer.getvalue()


def _parse_optional_rating(raw_value: str | None) -> int | None:
    """Parse optional 1-5 rating integer from CSV cell."""
    text = (raw_value or "").strip()
    if not text:
        return None
    rating = int(text)
    if 1 <= rating <= 5:
        return rating
    raise ValueError(f"Invalid personal_rating '{text}'; expected 1..5.")


def _parse_csv_row(row: dict[str, str | None]) -> CellarCreateRequest | None:
    """Parse a single CSV DictReader row into a CellarCreateRequest."""
    wine_id = _unsanitize_csv_cell(row.get("wine_id"))
    if not wine_id:
        return None
    qty_text = (row.get("quantity") or "1").strip() or "1"
    price_text = (row.get("purchase_price_eur") or "0").strip() or "0"
    location = _unsanitize_csv_cell(row.get("storage_location")) or "Bodega Principal"
    return CellarCreateRequest(
        wine_id=wine_id,
        quantity=max(1, int(qty_text)),
        purchase_price_eur=max(0.0, float(price_text)),
        storage_location=location,
        notes=_unsanitize_csv_cell(row.get("notes")),
        personal_rating=_parse_optional_rating(row.get("personal_rating")),
        tasting_notes=_unsanitize_csv_cell(row.get("tasting_notes")),
    )


def parse_cellar_csv_backup(raw_csv: str) -> list[CellarCreateRequest]:
    """Parse exported CSV text into validated CellarCreateRequest records."""
    reader = csv.DictReader(io.StringIO(raw_csv.strip()))
    if reader.fieldnames is None or "wine_id" not in reader.fieldnames:
        raise ValueError("CSV backup must include a 'wine_id' header column.")

    parsed: list[CellarCreateRequest] = []
    for row in reader:
        entry = _parse_csv_row(row)
        if entry is not None:
            parsed.append(entry)
    return parsed
