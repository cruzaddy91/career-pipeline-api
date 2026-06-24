# Portable Makefile. Bash (not zsh) so it runs on Linux CI and macOS alike.
SHELL := /bin/bash

# Prefer the project venv when it exists, fall back to python3 so CI works without one.
PY ?= $(if $(wildcard $(CURDIR)/.venv/bin/python),$(CURDIR)/.venv/bin/python,python3)

.PHONY: help up down install dev migrate makemigration test lint clean

help:
	@echo "make up           -- start local Postgres (Docker)"
	@echo "make down         -- stop local Postgres"
	@echo "make install      -- create .venv and install the package (editable, with dev extras)"
	@echo "make dev          -- run the API with autoreload at http://localhost:8000"
	@echo "make migrate      -- apply Alembic migrations up to head"
	@echo "make makemigration -- autogenerate a migration from model changes (msg=\"...\")"
	@echo "make test         -- run the test suite"
	@echo "make lint         -- run ruff"
	@echo "make clean        -- remove caches and build artifacts"

up:
	docker compose up -d

down:
	docker compose down

install:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -e ".[dev]"

dev:
	$(PY) -m uvicorn career_pipeline.main:app --reload --app-dir src

migrate:
	$(PY) -m alembic upgrade head

makemigration:
	$(PY) -m alembic revision --autogenerate -m "$(msg)"

test:
	$(PY) -m pytest

lint:
	$(PY) -m ruff check .

clean:
	rm -rf .pytest_cache .ruff_cache build dist *.egg-info src/*.egg-info
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
