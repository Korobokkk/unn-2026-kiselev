IMAGE=aiogram_async:latest
CONTAINER=aiogram_async
ENV=aiogram_async/.env

.PHONY: install build run stop logs ruff-cs-check ruff-linter-check mypy-check test pre-commit

install:
	uv sync --dev

build:
	docker build -t $(IMAGE) .

run: stop
	docker run --detach \
		--name $(CONTAINER) \
		--env-file $(ENV) \
		--restart unless-stopped \
		$(IMAGE)

stop:
	-docker stop $(CONTAINER)
	-docker rm $(CONTAINER)

logs:
	docker logs -f $(CONTAINER)


ruff-cs-check:
	uv run ruff format echo_bot pizza_bot aiogram_async tests/

ruff-linter-check:
	uv run ruff check echo_bot pizza_bot aiogram_async tests/

mypy-check:
	uv run mypy

test:
	PYTHONDONTWRITEBYTECODE=1 uv run pytest tests/

pre-commit: ruff-cs-check ruff-linter-check mypy-check test
