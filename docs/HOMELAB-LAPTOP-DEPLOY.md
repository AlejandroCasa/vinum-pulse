# Homelab Laptop Deployment Guide (Zero-Trust Triad + Tailscale)

Concise operator runbook to run **Vinum Pulse `v1.0.0`** inside the unified Gastronomy Triad Compose stack (`PostgreSQL 16 + Mise-en-Place-MD + Vinum Pulse + Larder-Ledger + Caddy`) on a hardened Linux laptop reached solely over Tailscale.

## 1. Host Hardening (Linux Laptop)

1. **Dedicated Non-Root Operator**: Disable direct root login and password SSH auth in `/etc/ssh/sshd_config` (`PermitRootLogin no`, `PasswordAuthentication no`), using SSH keys only.
2. **Automatic Security Patches**:
   ```bash
   sudo apt update && sudo apt install -y unattended-upgrades ufw
   sudo dpkg-reconfigure -plow unattended-upgrades
   ```
3. **Always-On Clamshell Mode**: Prevent laptop suspend on lid close in `/etc/systemd/logind.conf`:
   ```ini
   HandleLidSwitch=ignore
   HandleLidSwitchExternalPower=ignore
   HandleLidSwitchDocked=ignore
   ```
   Restart with `sudo systemctl restart systemd-logind`.
4. **Disk Encryption & Battery Cap**: Enable LUKS full-disk encryption and cap charging at 80% (e.g., `tlp` or vendor firmware) to preserve battery health.

## 2. Firewall (UFW) & Tailscale Zero-Trust Binding

Never expose PostgreSQL (`5432`) or raw app ports (`8000`, `8001`, `8002`) to LAN or WAN. Access everything over your private Tailnet:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --ssh

# Default-deny inbound traffic; allow only Tailnet interface
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow in on tailscale0
sudo ufw enable
```

Publish HTTPS endpoints via **Tailscale Serve** (automatic TLS certificates, zero open router ports):

```bash
sudo tailscale serve --bg --https=8440 http://127.0.0.1:8000  # Vinum Pulse
sudo tailscale serve --bg --https=8441 http://127.0.0.1:8001  # Mise-en-Place-MD
sudo tailscale serve --bg --https=8442 http://127.0.0.1:8002  # Larder-Ledger
```

> **Caddy Routing Note**: In `mise-en-place-md/deploy/homelab/Caddyfile`, prefer dedicated virtual hosts (`http://vinum.localhost:8080`, `http://mise.localhost:8080`, `http://larder.localhost:8080`) or dedicated Tailscale Serve ports above. Do **not** use the `/vinum/*` subpath rule as-is because the SPA fetches root-absolute `/static/...` and `/api/v1/...` paths.

## 3. Secrets & Environment (`.env`)

Copy `mise-en-place-md/deploy/homelab/.env.example` to `.env`, lock file permissions, and generate strong credentials:

```bash
cd /path/to/mise-en-place-md/deploy/homelab
cp .env.example .env
chmod 600 .env
openssl rand -hex 24   # Use for POSTGRES_PASSWORD
```

Key Vinum Pulse variables to set in `.env`:

| Variable | Recommended Homelab Value | Notes |
| :--- | :--- | :--- |
| `VINUM_IMAGE` | `vinum-pulse:1.0.0` | Overrides default `1.0.0-rc1` tag |
| `VINUM_DB_PATH` | `/data/vinum_pulse.db` | Persistent cellar/catalog SQLite DB (with volume below) |
| `VINUM_GASTRONOMY_PG_URL` | `postgresql+psycopg://gastronomy:<pw>@postgres:5432/gastronomy` | Shared PG16 bridge (`culinary`, `enology`, `pairing`) |
| `VINUM_MISE_EN_PLACE_BASE_URL` | `https://<laptop>.<tailnet>.ts.net:8441` | Browser deep-link base URL (or `http://mise.localhost:8080`) |
| `VINUM_LARDER_LEDGER_BASE_URL` | `https://<laptop>.<tailnet>.ts.net:8442` | Browser deep-link base URL (or `http://larder.localhost:8080`) |
| `VINUM_VISION_PROVIDER` | `ollama` | Switch to `stub` only for offline smoke tests |
| `VINUM_OLLAMA_BASE_URL` | `http://host.docker.internal:11434` | Reaches host Ollama from inside the container |
| `VINUM_OLLAMA_VISION_MODEL` | `qwen2.5vl:7b` | Alternative: `llama3.2-vision` |
| `VINUM_OLLAMA_ALLOWED_HOSTS` | `host.docker.internal` | Explicit SSRF allowlist entry |
| `VINUM_RATE_LIMIT_ENABLED` | `true` | Keeps per-IP token bucket active on mutations/compute |

## 4. Local Ollama Vision Setup (Host-Side)

Install Ollama on the Linux laptop so GPU/CPU inference stays 100% local (`0 EUR` API cost):

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5vl:7b
```

Bind Ollama only to loopback + the Docker bridge interface (never `0.0.0.0` if UFW is disabled). Create `/etc/systemd/system/ollama.service.d/override.conf`:

```ini
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
```

If calling Ollama from Docker on Linux via `host.docker.internal:host-gateway`, bind to the `docker0` IP (e.g., `172.17.0.1:11434`) or keep `VINUM_OLLAMA_BASE_URL` pointed to an isolated Ollama container on `gastronomy_net`, and mirror that exact host in `VINUM_OLLAMA_ALLOWED_HOSTS`.

## 5. Triad Compose Contract Findings & Override File

Read-only verification of `mise-en-place-md/deploy/homelab/` (`docker-compose.yml` + `Caddyfile`) confirmed compatibility with `Dockerfile`, `HEALTHCHECK` (`/healthz`), non-root `UID 10001`, `no-new-privileges`, `cap_drop: [ALL]`, PG16 `enology`/`culinary`/`pairing` SQL DDL, and `Larder-Ledger` `GET /api/v1/cellar` JSON contracts.

Drop a local `docker-compose.override.yml` alongside `docker-compose.yml` to add **persistent SQLite storage** (the base Compose defaults `VINUM_DB_PATH` to ephemeral `/tmp/vinum_pulse.db`) and **W53 Vision / Triad env vars**:

```yaml
services:
  vinum-pulse:
    extra_hosts:
      - "host.docker.internal:host-gateway"
    environment:
      VINUM_DB_PATH: /data/vinum_pulse.db
      VINUM_LARDER_LEDGER_BASE_URL: ${VINUM_LARDER_LEDGER_BASE_URL:-http://127.0.0.1:8002}
      VINUM_VISION_PROVIDER: ${VINUM_VISION_PROVIDER:-ollama}
      VINUM_OLLAMA_BASE_URL: ${VINUM_OLLAMA_BASE_URL:-http://host.docker.internal:11434}
      VINUM_OLLAMA_VISION_MODEL: ${VINUM_OLLAMA_VISION_MODEL:-qwen2.5vl:7b}
      VINUM_OLLAMA_ALLOWED_HOSTS: ${VINUM_OLLAMA_ALLOWED_HOSTS:-host.docker.internal}
    volumes:
      - gastronomy_homelab_vinum_data:/data

volumes:
  gastronomy_homelab_vinum_data:
    name: gastronomy_homelab_vinum_data
```

Start and validate the full Triad stack:

```bash
docker compose config --quiet
docker compose up --build -d
docker compose exec larder-ledger alembic upgrade head
```

### Triad Smoke Verification

```bash
curl -fsS http://127.0.0.1:8000/healthz
curl -fsS http://127.0.0.1:8000/metrics | grep -q vinum_pulse_catalog_wines_total
curl -fsS http://127.0.0.1:8000/api/v1/wines?limit=1
curl -fsS http://127.0.0.1:8000/api/v1/cellar?user_id=sommelier
curl -fsS http://127.0.0.1:8001/healthz
curl -fsS http://127.0.0.1:8002/healthz
curl -fsS http://127.0.0.1:8080/caddy-healthz
```

Check `http://127.0.0.1:8000/#bodega` for drinking-window Triad links (`Mise-en-Place-MD` & `Larder-Ledger`) and test a label photo scan (`POST /api/v1/wines/scan-label`).

## 6. Backups & Restore (PG16 + SQLite Cellar)

Both databases must be backed up nightly because personal cellar ratings/notes and `cellar_consumption_events` live in Vinum Pulse's SQLite DB (`/data/vinum_pulse.db`), while shared recipes and catalog projections live in PostgreSQL 16 (`culinary`, `enology`, `pairing`, `inventory`):

1. **PostgreSQL 16**: Run `mise-en-place-md/deploy/homelab/backup_pg.sh` (custom-format `.dump`, retention 14 days / 30 files).
2. **Vinum Pulse SQLite + Portable Export**:
   ```bash
   # Online-safe SQLite snapshot + portable JSON export
   docker compose exec -T vinum-pulse \
     python -c "import sqlite3; s=sqlite3.connect('/data/vinum_pulse.db'); d=sqlite3.connect('/tmp/vp_bak.db'); s.backup(d); d.close(); s.close()"
   docker compose cp vinum-pulse:/tmp/vp_bak.db ./backups/vinum_pulse_$(date -u +%Y%m%dT%H%M%SZ).db
   curl -fsS "http://127.0.0.1:8000/api/v1/cellar/export?format=json" > ./backups/vinum_cellar_latest.json
   ```
3. **Cron Schedule** (`crontab -e`):
   ```cron
   15 3 * * * /path/to/mise-en-place-md/deploy/homelab/backup_pg.sh >> /var/log/gastronomy-backup.log 2>&1
   ```
4. **Restore Cellar**: Upload `./backups/vinum_cellar_latest.json` via `#bodega` -> Importar Backup (`POST /api/v1/cellar/import`), or copy a `.db` snapshot back into the `gastronomy_homelab_vinum_data` volume.

## 7. Security Maintenance Note (VEX)

- `pip-audit` and `osv-scanner` report `CVE-2026-137940` (`GHSA-rr9w-vmjp-9cg9`, CVSS 5.7 Medium) in `pillow==13.0.0` (integer overflow in `ImageMath` `DIV_I`/`MOD_I` on mode `I` / TIFF images; `pillow==13.1.0` not yet published on PyPI as of `2026-12-30`).
- **Unreachable in Vinum Pulse**: `app/label_scanner.py` never imports `ImageMath`, rejects TIFF magic bytes with HTTP `415`, and converts uploads strictly to `RGB`/`RGBA`. Guarded by `tests/test_homelab_triad_contract.py` and tracked in `Makefile` / `.github/workflows/ci.yml` for review by `2027-01-31`.
- Upgrade `pillow>=13.1.0` and remove `--ignore-vuln CVE-2026-137940` as soon as `13.1.0` is available on PyPI.
