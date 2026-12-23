# Brainly API Makefile

.PHONY: help install test test-live lint format migrate migrate-create seed dev clean

VENV = .venv/bin
PYTHON = $(VENV)/python
UVICORN = $(VENV)/uvicorn
PYTEST = $(VENV)/pytest
RUFF = $(VENV)/ruff
ALEMBIC = $(VENV)/alembic

help:
	@echo "Brainly API - Available commands:"
	@echo "  make install       - Install dependencies (run once)"
	@echo "  make test          - Run fast tests (no external services)"
	@echo "  make test-live     - Run live tests (requires API keys in .env)"
	@echo "  make lint          - Run ruff linter"
	@echo "  make format        - Format code with ruff"
	@echo "  make migrate       - Run database migrations"
	@echo "  make migrate-create MSG='message' - Create new migration"
	@echo "  make seed          - Seed development data"
	@echo "  make dev           - Start development server"
	@echo "  make clean         - Clean cache files"

install:
	$(PYTHON) -m pip install -r requirements.txt
	$(PYTHON) -m pip install -r requirements-dev.txt

test:
	$(PYTEST) -v

test-live:
	$(PYTEST) -v -m live

lint:
	$(RUFF) check .

format:
	$(RUFF) format .
	$(RUFF) check --fix .

migrate:
	$(ALEMBIC) upgrade head

migrate-create:
	$(ALEMBIC) revision --autogenerate -m "$(MSG)"

seed:
	$(PYTHON) scripts/seed_dev.py

dev:
	$(UVICORN) app.main:app --reload

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true

live-check: test-live

.DEFAULT_GOAL := help