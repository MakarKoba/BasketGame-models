# ============================================================================
# CODE QUALITY & CODE STYLE
# ============================================================================

# Code formatting and automatic linter error correction
.PHONY: lint
lint:
	uv run --active ruff format .
	uv run --active ruff check --fix .
