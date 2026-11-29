# Vinum Pulse

![Quality Tier](https://img.shields.io/badge/Quality_Tier-L2-1E40AF)
![Archetype](https://img.shields.io/badge/Archetype-python--service-0F172A)

European real-time sommelier radar, dynamic cartographic terroir atlas, gastronomic pairing engine, grouped evening menu planner, and cellar valuation analytics platform. Built with Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 / SQLite, and an interactive *Caviste & Table* browser studio.

## Architecture

```mermaid
flowchart LR
  Client["4-Tab Browser Studio (#atlas, #carte, #veladas, #bodega)"] --> Security["SecurityHeaders + BodyLimit + TokenBucket"]
  Security --> API["FastAPI REST & UI Service"]
  API --> Engine["SommelierEngine + EnologyAnalyzer + Planner + CellarAnalytics"]
  Engine --> SQLite[("SQLite (wines, dishes, cellar_items)")]
  Engine -. optional .-> Bridge["GastronomyPostgresBridge (ACL)"]
  Bridge -.-> PG[("PostgreSQL 16 (culinary / enology / pairing)")]
```

- **Key Architectural Decisions**:
  - **Modular Enological Core**: Deterministic 5D Euclidean sensory matching (`app/sommelier.py`), automated wine entry analyzer with winery terroir inheritance (`app/enology_analyzer.py`), grouped-course evening beam-search planner (`app/planner.py`), and cellar valuation & drinking-window engine (`app/cellar_analytics.py`).
  - **Bidirectional Ecosystem Bridge**: Anti-Corruption Layer (`app/gastronomy_bridge.py`) translating *Mise en Place MD* `culinary.recipes` into the 10 canonical *La Carte* categories while excluding base sub-recipes and preserving recipe-less service items.
  - **Application-Layer Perimeter Security**: Hardened HTTP security headers (`CSP`, `HSTS`, `XFO`), per-IP token-bucket rate limiting on mutation/compute routes, and strict 32 KiB body payload limits (`app/security.py`).

## Tech Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| Runtime & API | Python 3.12 · `uv` · FastAPI · Pydantic v2 | Typed HTTP API, OpenAPI 3.1, and settings validation |
| Persistence | SQLite · SQLAlchemy 2.0 · PostgreSQL 16 (`psycopg`) | Local cellar/catalog storage & optional shared culinary bridge |
| Frontend | Semantic HTML · TailwindCSS · Chart.js · Leaflet.js · SVG | 4-tab SPA workspace, 5D radar, OSM/IGN/SVG atlas, print menu |
| Quality & SecOps | Black · Isort · Ruff · Mypy (`--strict`) · Bandit · Semgrep · Xenon · Gitleaks · Zizmor | Tiered `L2` deterministic verification & container hardening |

## Quick Start

### Prerequisites
- WSL 2 / Linux with `uv` (`>= 0.5`), `make`, and Docker (optional for container builds).

### Local Development
```bash
cp .env.example .env
make install
make dev
```
- **Application UI / Root**: `http://127.0.0.1:8080`
- **OpenAPI Interactive Docs**: `http://127.0.0.1:8080/docs`
- **Health Probe**: `http://127.0.0.1:8080/healthz`

### Hardened Container Execution
```bash
make docker
```

## Configuration

| Variable | Default | Description |
| :--- | :--- | :--- |
| `VINUM_DATABASE_URL` | `sqlite:///./vinum_pulse.db` | SQLAlchemy database connection string |
| `VINUM_DB_PATH` | `None` | Optional explicit SQLite path (e.g. `/tmp/vinum_pulse.db` in containers) |
| `VINUM_GASTRONOMY_PG_URL` | `None` | Optional PostgreSQL 16 DSN for shared *Mise en Place MD* sync |
| `VINUM_MISE_EN_PLACE_BASE_URL` | `http://127.0.0.1:8001` | Deep-link base URL for linked culinary recipes |
| `VINUM_RATE_LIMIT_ENABLED` | `true` | Enable per-IP token-bucket rate limiting on mutation/pairing routes |
| `VINUM_AI_API_KEY` | unset | Optional API key for LLM tasting-note enrichment on manual wine entry |

## Verification & Security Gates

Governed at **Level `L2`** under the workspace `L0–L4` Quality & DevSecOps standard:

```bash
make test   # Fast unit and integration test suite (>= 85% coverage, 0 warnings)
make check  # Full 1:1 local parity gate matching GitHub Actions CI
```

### Repository Layout
```text
├── app/            # FastAPI routes, schemas, sommelier, analyzer, planner, analytics, bridge & UI
├── tests/          # Deterministic unit, integration, bridge ACL, and security middleware tests
├── .github/        # 4-phase GitHub Actions CI/CD workflow with pinned SHA actions
├── Dockerfile      # Multi-stage non-root container image (UID 10001 + AWS Lambda Web Adapter)
└── Makefile        # Universal developer entrypoint (install, dev, test, check, docker)
```
