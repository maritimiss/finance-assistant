build:
	docker compose -f docker-compose.yaml build bot api
up:
	docker compose -f docker-compose.yaml up -d bot api
rebuild:
	docker compose -f docker-compose.yaml up --build -d --force-recreate bot api
run_migrations:
	docker compose -f docker-compose.yaml run --rm migration-runner
check_lint:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff check .
format:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff format . --check
format-fix:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff format .
check_format:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff format . --check


