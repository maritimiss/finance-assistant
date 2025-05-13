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