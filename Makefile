build:
	docker compose -f docker-compose.yaml build
up:
	docker-compose -f docker-compose.yaml up -d
rebuild:
	docker compose -f docker-compose.yaml build bot api
stop_all_services:
	docker compose -f docker-compose.yaml stop bot api
up_all_services:
	docker compose -f docker-compose.yaml up -d
remove_stopped_containers:
	docker compose -f docker-compose.yaml rm bot api
check_lint:
	docker compose -f docker-compose.yaml run --rm bot ruff check .
format:
	docker compose -f docker-compose.yaml run --rm bot ruff format .
