.PHONY: dev run lint format test audit

dev:
	uv sync --all-groups

run:
	uv run streamlit run app.py

lint:
	uv run ruff format --check . && uv run ruff check . && uv run ty check

format:
	uv run ruff format . && uv run ruff check --fix .

test:
	uv run pytest

audit:
	uv run pip-audit
