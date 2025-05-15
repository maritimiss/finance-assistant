build:
	docker compose build
up:
	docker-compose up -d
rebuild:
	docker compose build bot api
stop_all_services:
	docker compose stop bot api
up_all_services:
	docker compose up -d
remove_stopped_containers:
	docker compose rm bot api
check_lint:
	docker compose run --rm bot ruff check .
format:
	docker compose run --rm bot ruff format .
