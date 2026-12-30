# Changelog

All notable changes to **Vinum Pulse** are documented in this file.

## [1.0.0] - 2026-12-30

### Added
- **Homelab Triad Verification & Hardening Guide (`docs/HOMELAB-LAPTOP-DEPLOY.md`)**: Documented hardened Linux laptop deployment, UFW + Tailscale zero-trust binding, local Ollama Vision gateway wiring, PG16 + SQLite backup/restore, Caddy virtual-host guidance, and persistent `docker-compose.override.yml` (`/data` volume).
- **Automated Triad Contract & VEX Regression Suite (`tests/test_homelab_triad_contract.py`)**: Verified `GET /healthz`, `Larder-Ledger` `GET /api/v1/cellar` projection contract, `Mise-en-Place-MD` `01_gastronomy_schema.sql` DDL parity, Homelab Compose service contract, `Settings` env bindings, Docker gateway SSRF allowlist, and `CVE-2026-137940` `ImageMath`/TIFF unreachability guard.
- **Ollama Vision Label Scanner HITL & EXIF Stripping (`POST /api/v1/wines/scan-label`)**: Added isolated `5 MiB` upload limit (keeping `32 KiB` on JSON routes), JPEG/PNG/WebP magic-byte enforcement, decompression-bomb protection, EXIF/GPS/XMP stripping via WebP re-encoding, SSRF-guarded `OllamaVisionLabelProvider`, deterministic `StubVisionLabelProvider`, and Human-in-the-Loop prefill inside `#add-wine-modal` (`W53 P0`).
- **1-Click Uncork Feedback & Triad Dinner Bridge (`POST /api/v1/cellar/{item_id}/consume`)**: Added atomic stock decrement with `409 Conflict` guard, persistent `cellar_consumption_events`, bounded soft 5D sensory bias (`[-0.6, +0.6]`), and sanitized `DrinkingWindowAlert` deep links to `Mise-en-Place-MD` and `Larder-Ledger` (`W53 P0`).
- **Veladas Regional Filter, Forced Wine Pinning & Value Spanish Wines**: Added `preferred_appellation`, `forced_wine_id`, static ES-module cache busting (`no-cache` + SHA hash), and 25 value Spanish wines including *Carabal Rasgo 2019* (250 total wines/vermouths, 35 appellations).

### Changed
- Aligned package, OpenAPI, Kubernetes Deployment, and CI contract version metadata to `1.0.0` GA (`pyproject.toml`, `app/__init__.py`, `app/main.py`, `k8s/deployment.yaml`, `.github/workflows/ci.yml`).
- Created non-root writable `/data` mount directory (`UID 10001`) in `Dockerfile` to support persistent SQLite volumes in Docker Compose and Kubernetes.
- Recorded explicit single-CVE VEX ignore (`CVE-2026-137940` / `pillow==13.0.0`, unreachable `ImageMath`/TIFF path, review by `2027-01-31`) with 1:1 parity across `Makefile` and `.github/workflows/ci.yml`.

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
