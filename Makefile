.DEFAULT_GOAL := help

help: ## List the targets
	@grep -E '^[a-z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

install: ## Install the dependencies, the dev tools included
	uv sync --group dev

lock: ## Refresh the lockfile, or only PACKAGE=<name>
	uv lock $(if $(PACKAGE),--upgrade-package $(PACKAGE),--upgrade)

format: ## Format the code
	uv run ruff format .

lint: ## Lint the code
	uv run ruff check .

imports: ## Check the import contracts
	uv run lint-imports .importlinter

typecheck: ## Type-check the code
	uv run ty check

test: ## Run the tests
	uv run pytest -n auto --disable-warnings

check: ## Run every check CI runs
	uv run ruff format --check .
	$(MAKE) lint imports typecheck test

run: ## Serve the API on localhost:8006
	uv run granian --interface asgi --factory --host 127.0.0.1 --port 8006 bootstrap.application.chat_application:create_chat_application

image: ## Build the image as chat-bridge:local
	docker build -f devops/docker/Dockerfile -t chat-bridge:local .

hooks: ## Install the git hooks
	uv run pre-commit install --hook-type pre-commit --hook-type pre-push
