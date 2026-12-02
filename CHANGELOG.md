# Changelog

All notable changes to **Vinum Pulse** are documented in this file.

## [1.0.0-rc1] - 2026-12-02

### Added
- **Modular Frontend Workspace**: Decomposed the single-file UI into Jinja2 templates (`app/templates/index.html`), dedicated stylesheets (`app/static/css/main.css`, `app/static/css/print.css`), and domain-scoped native ES Modules (`app/static/js/`) served via FastAPI `StaticFiles`.
- **Prometheus Observability (`GET /metrics`)**: Deterministic Prometheus `0.0.4` text-format metrics tracking pairing queries by D.O./country, compatibility score sums, evening menu plans by occasion/courses/groups, manual wine additions, and live cellar valuation/stock gauges.
- **Hardened Kubernetes Manifests & OPA/Rego Policies**: Added `k8s/deployment.yaml`, `k8s/service.yaml`, and `k8s/networkpolicy.yaml` (`runAsNonRoot: true`, `UID 10001`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, dropped capabilities, `/healthz` probes, and zero-trust `NetworkPolicy`) validated with `conftest` (`policy/k8s_security.rego`).
- **Personal Tasting Notes & Portable Cellar Backup**: Added 1–5 star personal ratings (`personal_rating`) and tasting notes (`tasting_notes`) with SQLite schema migration, `PATCH /api/v1/cellar/{item_id}`, RFC 4180 CSV/JSON export (`GET /api/v1/cellar/export`) with formula-injection sanitization, and 1-click backup restore (`POST /api/v1/cellar/import`).

## [0.4.0] - 2026-11-29

### Added
- Cellar valuation & drinking-window alerts (`GET /api/v1/cellar/analytics`).
- Country preference filter in *La Carte* pairing recommendations (`preferred_country`).
- Grouped courses shared-bottle evening menu optimizer (`course_groups` / `bottle_groups`).
- Editorial A4 printable menu card with inline SVG progression curve and single-page fit controls.
- Manual global wine entry (`POST /api/v1/wines`) with deterministic 5D enological analyzer and winery terroir inheritance.
- Bidirectional `Mise en Place MD -> Vinum Pulse` Anti-Corruption Layer recipe sync (`app/gastronomy_bridge.py`).

## [0.3.0] - 2026-11-24

### Added
- 25 curated Spanish vermouths, `"Pasta"` culinary section (50 total dishes across 10 sections), and flexible 3-to-7 course evening menu planner.

## [0.2.0] - 2026-11-19

### Added
- European 200+ wine catalog across Spain, France, Italy, and England with zero-key OSM/IGN/SVG cartography and perimeter security middlewares (`CSP`, `HSTS`, `RateLimitMiddleware`, `BodySizeLimitMiddleware`).

## [0.1.0] - 2026-11-01

### Added
- Initial FastAPI sommelier radar, SQLite cellar persistence, and 5D Euclidean pairing engine.
