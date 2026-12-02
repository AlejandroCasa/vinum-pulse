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
	uv run pip-audit
	uv run xenon --max-absolute B --max-modules A --max-average A app/
	uvx semgrep scan --config p/python --config p/owasp-top-ten --error app/
	uv run pytest -v --cov=app --cov-report=term-missing --cov-fail-under=85
	conftest verify --policy policy
	conftest test --policy policy k8s/
	gitleaks detect --no-banner
	zizmor .github/workflows/

docker:
	docker build -t vinum-pulse:latest .
