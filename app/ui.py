"""UI template renderer for Vinum Pulse 4-tab SPA workspace."""

import hashlib
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

_APP_DIR = Path(__file__).resolve().parent
_TEMPLATES_DIR = _APP_DIR / "templates"
_STATIC_DIR = _APP_DIR / "static"
_JINJA_ENV = Environment(
    loader=FileSystemLoader(str(_TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def compute_static_asset_version() -> str:
    """Compute a short deterministic fingerprint across static JS/CSS assets."""
    digest = hashlib.sha256()
    if _STATIC_DIR.exists():
        for path in sorted(_STATIC_DIR.rglob("*")):
            if path.is_file() and path.suffix in {".js", ".css"}:
                rel = path.relative_to(_STATIC_DIR).as_posix()
                digest.update(rel.encode("utf-8"))
                digest.update(path.read_bytes())
    return digest.hexdigest()[:10]


def render_dashboard_html(
    wine_count: int = 250,
    region_count: int = 35,
    country_count: int = 4,
) -> str:
    """Render the Jinja2 dashboard template with live database KPI counters."""
    template = _JINJA_ENV.get_template("index.html")
    return template.render(
        wine_count=wine_count,
        region_count=region_count,
        country_count=country_count,
        asset_version=compute_static_asset_version(),
    )


DASHBOARD_HTML: str = render_dashboard_html()
