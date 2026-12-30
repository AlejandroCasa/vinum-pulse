# Vinum Pulse

![Quality Tier](https://img.shields.io/badge/Quality_Tier-L2-1E40AF)
![Archetype](https://img.shields.io/badge/Archetype-python--service-0F172A)
![Release](https://img.shields.io/badge/Release-v1.0.0-6B1D28)

European real-time sommelier radar, dynamic cartographic terroir atlas, gastronomic pairing engine, grouped evening menu planner, and cellar valuation analytics platform. Built with Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 / SQLite, Jinja2 templates, and native ES Modules in a *Caviste & Table* browser studio.

## Architecture

```mermaid
flowchart LR
  Client["4-Tab Browser Studio (#atlas, #carte, #veladas, #bodega)"] --> Security["SecurityHeaders + BodyLimit + TokenBucket"]
  Security --> API["FastAPI REST, StaticFiles & /metrics"]
  API --> Engine["SommelierEngine + EnologyAnalyzer + Planner + CellarAnalytics + Metrics"]
  Engine --> SQLite[("SQLite (wines, dishes, cellar_items)")]
  Engine -. optional .-> Bridge["GastronomyPostgresBridge (ACL)"]
  Bridge -.-> PG[("PostgreSQL 16 (culinary / enology / pairing)")]
```

- **Key Architectural Decisions**:
  - **Modular Enological Core**: Deterministic 5D Euclidean sensory matching (`app/sommelier.py`), automated wine entry analyzer with winery terroir inheritance (`app/enology_analyzer.py`), grouped-course evening beam-search planner (`app/planner.py`), and cellar valuation, drinking-window alerts, and portable JSON/CSV backup (`app/cellar_analytics.py`, `app/cellar_export.py`).
  - **Modular Web Studio**: Jinja2 template (`app/templates/index.html`), dedicated screen/print stylesheets (`app/static/css/`), and domain-scoped ES Modules (`app/static/js/`) served via FastAPI `StaticFiles` with zero mandatory frontend build step.
  - **Bidirectional Ecosystem Bridge**: Anti-Corruption Layer (`app/gastronomy_bridge.py`) translating *Mise en Place MD* `culinary.recipes` into the 10 canonical *La Carte* categories while excluding base sub-recipes and preserving recipe-less service items.
  - **Observability & Cloud Readiness**: Deterministic Prometheus `0.0.4` telemetry (`GET /metrics` via `app/metrics.py`), hardened non-root Kubernetes manifests (`k8s/`) validated against OPA/Rego (`policy/`), unified Homelab Triad Compose compatibility (`Mise-en-Place-MD` + `Larder-Ledger` + `PG16` + `Caddy`), and AWS (`Cloud-Foundation`) deployment readiness.
  - **Application-Layer Perimeter Security**: Hardened HTTP security headers (`CSP`, `HSTS`, `XFO`), per-IP token-bucket rate limiting on mutation/compute routes, strict `32 KiB` JSON body limits (`5 MiB` isolated on `POST /api/v1/wines/scan-label`), JPEG/PNG/WebP magic-byte sanitization + EXIF/GPS stripping, and SSRF-guarded local Ollama Vision inference (`app/security.py`, `app/label_scanner.py`).

## Tech Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| Runtime & API | Python 3.12 · `uv` · FastAPI · Pydantic v2 | Typed HTTP API, OpenAPI 3.1, `/metrics`, and settings validation |
| Persistence | SQLite · SQLAlchemy 2.0 · PostgreSQL 16 (`psycopg`) | Local cellar/catalog storage & optional shared culinary bridge |
| Frontend | Jinja2 · Semantic HTML · CSS (`main.css`, `print.css`) · ES Modules · Chart.js · Leaflet.js | 4-tab SPA workspace, 5D radar, OSM/IGN/SVG atlas, A4 print menu |
| Platform & SecOps | Docker · Kubernetes (`k8s/`) · OPA/Rego (`conftest`) · Trivy · Semgrep · Bandit · Gitleaks · Zizmor | Tiered `L2` deterministic verification & zero-trust container hardening |

## Quick Start

### Prerequisites
- WSL 2 / Linux with `uv` (`>= 0.5`), `make`, `conftest` (optional for local OPA checks), and Docker (optional for container builds).

### Local Development
```bash
cp .env.example .env
make install
make dev
```
- **Application UI / Root**: `http://127.0.0.1:8080`
- **OpenAPI Interactive Docs**: `http://127.0.0.1:8080/docs`
- **Health Probe & Prometheus Metrics**: `http://127.0.0.1:8080/healthz` · `http://127.0.0.1:8080/metrics`

### Hardened Container & Kubernetes Verification
```bash
make docker
conftest test --policy policy k8s/
```
For unified Homelab Triad deployment (hardened Linux laptop + Tailscale + PostgreSQL 16 + Ollama Vision + `Mise-en-Place-MD` + `Larder-Ledger` + Caddy), follow [docs/HOMELAB-LAPTOP-DEPLOY.md](docs/HOMELAB-LAPTOP-DEPLOY.md).

## Configuration

| Variable | Default | Description |
| :--- | :--- | :--- |
| `VINUM_DATABASE_URL` | `sqlite:///./vinum_pulse.db` | SQLAlchemy database connection string |
| `VINUM_DB_PATH` | `None` | Optional explicit SQLite path (e.g. `/data/vinum_pulse.db` in K8s) |
| `VINUM_GASTRONOMY_PG_URL` | `None` | Optional PostgreSQL 16 DSN for shared *Mise en Place MD* sync |
| `VINUM_MISE_EN_PLACE_BASE_URL` | `http://127.0.0.1:8001` | Deep-link base URL for linked culinary recipes |
| `VINUM_LARDER_LEDGER_BASE_URL` | `http://127.0.0.1:8002` | Base URL for *Larder-Ledger* FEFO dinner bridge links |
| `VINUM_VISION_PROVIDER` | `ollama` | Label scanner backend (`ollama` or offline deterministic `stub`) |
| `VINUM_OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Local Ollama endpoint (SSRF-guarded loopback/allowlisted host) |
| `VINUM_OLLAMA_VISION_MODEL` | `qwen2.5vl:7b` | Vision model tag (e.g. `qwen2.5vl:7b` or `llama3.2-vision`) |
| `VINUM_OLLAMA_ALLOWED_HOSTS` | empty | Optional comma-separated private Homelab host allowlist for SSRF guard |
| `VINUM_RATE_LIMIT_ENABLED` | `true` | Enable per-IP token-bucket rate limiting on mutation/pairing routes |
| `VINUM_AI_API_KEY` | unset | Optional API key for LLM tasting-note enrichment on manual wine entry |

## Verification & Security Gates

Governed at **Level `L2`** under the workspace `L0–L4` Quality & DevSecOps standard:

```bash
make test   # Fast unit and integration test suite (>= 85% coverage, 0 warnings)
make check  # Full 1:1 local parity gate matching GitHub Actions CI + conftest OPA checks
```

### Repository Layout
```text
├── app/
│   ├── templates/  # Jinja2 HTML entrypoint (index.html)
│   ├── static/     # Dedicated main.css, print.css & domain ES Modules (js/)
│   ├── catalog/    # 250 European wines/vermouths, 50 dishes & 35 appellations
│   └── *.py        # FastAPI routes, schemas, sommelier, planner, scanner, feedback, metrics & security
├── docs/           # Operator guides (HOMELAB-LAPTOP-DEPLOY.md)
├── k8s/            # Hardened Kubernetes Deployment, ClusterIP Service & NetworkPolicy
├── policy/         # OPA/Rego security policies & unit tests validated via conftest
├── tests/          # Unit, integration, bridge ACL, Triad contract, K8s, metrics & security tests
├── .github/        # 4-phase GitHub Actions CI/CD workflow with pinned SHA actions
├── Dockerfile      # Multi-stage non-root container image (UID 10001 + AWS Lambda Web Adapter)
└── Makefile        # Universal developer entrypoint (install, dev, test, check, docker)
```
