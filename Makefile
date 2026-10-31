.PHONY: test lint typecheck check
test:
	uv run pytest
lint:
	uv run ruff check .
	uv run ruff format --check .
typecheck:
	uv run mypy src
check: lint typecheck test
