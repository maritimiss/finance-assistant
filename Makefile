build:
	docker compose -f docker-compose.yaml build
up:
	docker-compose -f docker-compose.yaml up -d
rebuild:
	docker compose -f docker-compose.yaml build bot api
stop-all-services:
	docker compose -f docker-compose.yaml stop bot api
up-all-services:
	docker compose -f docker-compose.yaml up -d
remove-stopped-containers:
	docker compose -f docker-compose.yaml rm bot api
lint:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff check .
lint-fix:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff check . --fix
format:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff format . --check
format-fix:
	docker compose -f docker-compose-dev-box.yaml run --rm dev_box ruff format .

