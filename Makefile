.PHONY: install dev test check docker

install:
	uv sync --frozen

dev:
	uv run uvicorn app.main:app --reload --port 8080

test:
	uv run pytest -v --cov=app --cov-report=term-missing --cov-fail-under=85

check:
	uv lock --check
	uv run black --check .
	uv run isort --check-only --profile black .
	uv run ruff check .
	uv run mypy --strict app tests
	uv run bandit -c pyproject.toml -r app/
	# VEX: CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9, pillow==13.0.0) is unreachable: ImageMath is never used and TIFF magic bytes return 415. Review/remove on pillow>=13.1.0 (review by 2027-01-31).
	uv run pip-audit --ignore-vuln CVE-2026-137940
	uv run xenon --max-absolute B --max-modules A --max-average A app/
	uvx semgrep scan --config p/python --config p/owasp-top-ten --error app/
	uv run pytest -v --cov=app --cov-report=term-missing --cov-fail-under=85
	conftest verify --policy policy
	conftest test --policy policy k8s/
	gitleaks detect --no-banner
	zizmor .github/workflows/

docker:
	docker build -t vinum-pulse:latest .
