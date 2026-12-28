# cassandra-csv development tasks.
# Requires: uv (https://docs.astral.sh/uv/), Docker (for integration tests).

.PHONY: help setup format lint test test-integration check clean

help: ## list the available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  make %-16s %s\n", $$1, $$2}'

setup: ## create the environment and install dev dependencies
	uv sync

format: ## auto-format the code
	uv run ruff format

lint: ## run the linter
	uv run ruff check

test: ## run the unit tests (integration tests skipped without Cassandra)
	uv run pytest -m "not integration"

test-integration: ## start Cassandra via Docker and run the full test suite
	docker compose up -d --wait
	@status=0; uv run pytest || status=$$?; docker compose down; exit $$status

check: ## run everything CI runs (format check + lint + full test suite)
	uv run ruff format --check
	uv run ruff check
	$(MAKE) test-integration

clean: ## remove build artifacts and the compose stack
	docker compose down
	rm -rf dist build .pytest_cache
