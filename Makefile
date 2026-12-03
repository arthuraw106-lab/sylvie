# Sylvie Makefile
# Usage: make <target>
# Common targets: dev, test, lint, typecheck, up, down, migrate, nlu-eval

.PHONY: help dev test lint typecheck format check up down migrate seed nlu-eval clean install pre-commit

# Default target
help:
	@echo "Sylvie - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install       - Install dependencies with uv/pip"
	@echo "  make dev           - Full development setup (install + pre-commit + migrate)"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint          - Run ruff linter"
	@echo "  make format        - Auto-fix with ruff"
	@echo "  make typecheck     - Run mypy type checker"
	@echo "  make check         - Run all checks (lint + typecheck + test)"
	@echo "  make pre-commit    - Install and run pre-commit hooks"
	@echo ""
	@echo "Testing:"
	@echo "  make test          - Run all tests (unit + integration)"
	@echo "  make test-unit     - Run unit tests only"
	@echo "  make test-integration - Run integration tests only"
	@echo "  make test-security - Run security tests (release gates)"
	@echo "  make test-e2e      - Run end-to-end tests"
	@echo "  make nlu-eval      - Run NLU corpus evaluation"
	@echo "  make redteam       - Run red-team/abuse evaluation"
	@echo "  make golden        - Run golden file regression tests"
	@echo ""
	@echo "Database:"
	@echo "  make migrate       - Run Alembic migrations"
	@echo "  make migration MSG=\"message\" - Create new migration"
	@echo "  make seed          - Seed database with test data"
	@echo "  make db-reset      - Drop and recreate database (dev only)"
	@echo ""
	@echo "Docker/Deployment:"
	@echo "  make up            - Start development stack (docker compose)"
	@echo "  make down          - Stop development stack"
	@echo "  make logs          - Follow docker compose logs"
	@echo "  make build         - Build all Docker images"
	@echo ""
	@echo "Documentation:"
	@echo "  make docs          - Build and serve MkDocs"
	@echo "  make adr NEW=\"Title\" - Create new ADR"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean         - Remove build artifacts, cache, __pycache__"
	@echo "  make schema-gen    - Generate JSON schemas from Pydantic models"

# Python & UV
UV := uv
PYTHON := python3
PIP := $(UV) pip

# Install dependencies
install:
	$(UV) sync --all-extras

dev: install pre-commit migrate
	@echo "Development environment ready!"

# Code Quality
lint:
	$(UV) run ruff check .

format:
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

typecheck:
	$(UV) run mypy .

check: lint typecheck test

pre-commit:
	$(UV) run pre-commit install
	$(UV) run pre-commit run --all-files

# Testing
test:
	$(UV) run pytest -x

test-unit:
	$(UV) run pytest tests/unit -v

test-integration:
	$(UV) run pytest tests/integration -v

test-security:
	$(UV) run pytest tests/security -v

test-e2e:
	$(UV) run pytest tests/e2e -v

nlu-eval:
	$(UV) run pytest tests/nlu_corpus -v

redteam:
	$(UV) run pytest tests/redteam -v

golden:
	$(UV) run pytest tests/golden -v

# Database
migrate:
	$(UV) run alembic upgrade head

migration:
	@if [ -z "$(MSG)" ]; then echo "Usage: make migration MSG=\"description\""; exit 1; fi
	$(UV) run alembic revision --autogenerate -m "$(MSG)"

seed:
	$(UV) run python -m db.seed

db-reset:
	@echo "WARNING: This will drop all data!"
	@read -p "Continue? [y/N] " -n 1 -r; echo; if [[ ! $$REPLY =~ ^[Yy]$$ ]]; then exit 1; fi
	$(UV) run alembic downgrade base
	$(UV) run alembic upgrade head
	$(UV) run python -m db.seed

# Docker
COMPOSE_FILE := deploy/docker/docker-compose.yml
COMPOSE := docker compose -f $(COMPOSE_FILE)

up:
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down -v

logs:
	$(COMPOSE) logs -f

build:
	$(COMPOSE) build

# Documentation
docs:
	$(UV) run mkdocs serve

adr:
	@if [ -z "$(NEW)" ]; then echo "Usage: make adr NEW=\"ADR Title\""; exit 1; fi
	@NUM=$$(ls docs/adr | wc -l | xargs printf "%04d"); \
	TITLE=$$(echo "$(NEW)" | sed 's/ /-/g' | tr '[:upper:]' '[:lower:]'); \
	FILE="docs/adr/$$NUM-$$TITLE.md"; \
	cp docs/adr/template.md "$$FILE" 2>/dev/null || cat > "$$FILE" <<'EOF'; \
	echo "Created $$FILE"
EOF

# Schema Generation
schema-gen:
	$(UV) run python -m scripts.generate_schemas

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf .coverage htmlcov dist build *.egg-info 2>/dev/null || true

# CI Simulation
ci: check
	@echo "All CI checks passed!"