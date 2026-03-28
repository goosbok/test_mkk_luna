.PHONY: build up clean migrate makemigrations migrate-down test test-processor test-all dev-build dev-up dev-down dev-logs env-init

env-init:
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo ".env файл создан из .env.example"; \
	else \
		echo ".env файл уже существует"; \
	fi

build:
	docker compose build

up: env-check
	docker compose up -d

dev-build:
	docker compose -f docker-compose.yaml -f docker-compose.local.yml build

dev-up: env-check
	docker compose -f docker-compose.yaml -f docker-compose.local.yml up -d

dev-down:
	docker compose -f docker-compose.yaml -f docker-compose.local.yml down

dev-logs:
	docker compose -f docker-compose.yaml -f docker-compose.local.yml logs -f

clean:
	docker compose down -v --rmi local
	docker compose -f docker-compose.yaml -f docker-compose.local.yml down -v --rmi local

#создание миграции
makemigrations:
	docker compose run --rm migrator alembic revision --autogenerate -m "Auto migration"

#применение миграций
migrate:
	docker compose run --rm migrator alembic upgrade head

# откат последней миграции
migrate-down:
	docker compose run --rm migrator alembic downgrade -1

# запуск тестов API gateway в контейнере
test:
	docker compose -f docker-compose.yaml -f docker-compose.local.yml exec web pip install -q -r /app/requirements-test.txt
	docker compose -f docker-compose.yaml -f docker-compose.local.yml exec -e PYTHONPATH=/app web pytest /app/tests/ -v --tb=short

#запуск тестов процессора в контейнере
test-processor:
	docker compose -f docker-compose.yaml -f docker-compose.local.yml exec payment-processor pip install -q -r /app/requirements-test.txt
	docker compose -f docker-compose.yaml -f docker-compose.local.yml exec -e PYTHONPATH=/app payment-processor pytest /app/tests/ -v --tb=short

test-all: test test-processor