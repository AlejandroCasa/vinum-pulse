"""UI template renderer for Vinum Pulse 4-tab SPA workspace."""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

_TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
_JINJA_ENV = Environment(
    loader=FileSystemLoader(str(_TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def render_dashboard_html(
    wine_count: int = 225,
    region_count: int = 34,
    country_count: int = 4,
) -> str:
    """Render the Jinja2 dashboard template with live database KPI counters."""
    template = _JINJA_ENV.get_template("index.html")
    return template.render(
        wine_count=wine_count,
        region_count=region_count,
        country_count=country_count,
    )


DASHBOARD_HTML: str = render_dashboard_html()
