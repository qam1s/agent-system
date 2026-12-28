default:
    @just --list

run:
    uv run fastapi run

dev:
    uv run fastapi dev

test:
    uv run pytest

front:
    uv run python -m front.main

lint:
    uv run ruff check .
    uv run ruff format --check .

typecheck:
    uv run ty check

check: lint typecheck test

hooks:
    uv run pre-commit install --hook-type pre-commit --hook-type pre-push
