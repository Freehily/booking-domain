# --------- Config ---------
NETWORK          ?= booking-net
DB_CONTAINER     ?= booking-db
DB_IMAGE         ?= postgis/postgis:16-3.4

# host port -> container 5432
DB_HOST_PORT     ?= 5433
DB_NAME          ?= booking_test
DB_USER          ?= postgres
DB_PASSWORD      ?= postgres

# URLs
DB_URL_LOCAL   := postgresql+psycopg2://$(DB_USER):$(DB_PASSWORD)@localhost:$(DB_HOST_PORT)/$(DB_NAME)?sslmode=disable
DB_URL_DOCKER  := postgres://$(DB_USER):$(DB_PASSWORD)@$(DB_CONTAINER):5432/$(DB_NAME)?sslmode=disable

POETRY          ?= poetry

# --------- Helpers ---------
.DEFAULT_GOAL := help
.PHONY: help
help:
	@echo "make db-up        # Start PostGIS (Docker) on $(DB_HOST_PORT), create $(NETWORK)"
	@echo "make db-down      # Stop & remove DB container"
	@echo "make db-logs      # Tail DB logs"
	@echo "make db-wait      # Wait until DB is ready"
	@echo "make migrate      # Alembic upgrade head against local Docker DB"
	@echo "make seed         # Seed demo data via CLI"
	@echo "make count        # Quick row counts"
	@echo "make db-ui        # Launch pgweb on http://localhost:8081 (Docker)"
	@echo "make psql         # Open psql shell (Docker)"
	@echo "make test         # Run pytest against local Docker DB"
	@echo ""
	@echo "Supabase viewer:"
	@echo "  make supabase-ui SUPABASE_URL='postgres://user:pass@host:5432/postgres?sslmode=require'"

# --------- Docker: DB lifecycle ---------
.PHONY: db-net
db-net:
	@docker network inspect $(NETWORK) >/dev/null 2>&1 || docker network create $(NETWORK)

.PHONY: db-up
db-up: db-net
	@docker run -d --name $(DB_CONTAINER) --network $(NETWORK) \
	-e POSTGRES_PASSWORD=$(DB_PASSWORD) -e POSTGRES_DB=$(DB_NAME) \
	-p $(strip $(DB_HOST_PORT)):5432 $(DB_IMAGE) 

.PHONY: db-down
db-down:
	@docker rm -f $(DB_CONTAINER) >/dev/null 2>&1 || true

.PHONY: db-logs
db-logs:
	docker logs -f $(DB_CONTAINER)

# Wait for DB using pg_isready from the postgres image (no local deps)
.PHONY: db-wait
db-wait:
	@echo "Waiting for DB @ $(DB_CONTAINER):5432 ..."
	@until docker run --rm --network $(NETWORK) postgres:16 pg_isready -h $(DB_CONTAINER) -p 5432 -U $(DB_USER) >/dev/null 2>&1; do \
		sleep 0.5; \
	done
	@echo "DB is ready."

# --------- Migrations & seeds ---------
.PHONY: migrate
migrate:
	@echo "Migrating with Alembic -> head"
	@DATABASE_URL="$(DB_URL_LOCAL)" $(POETRY) run alembic upgrade head

.PHONY: seed
seed:
	@echo "Seeding demo data"
	@DATABASE_URL="$(DB_URL_LOCAL)" $(POETRY) run booking-cli seed-demo

.PHONY: count
count:
	@DATABASE_URL="$(DB_URL_LOCAL)" $(POETRY) run booking-cli count

# --------- Browsers / shells ---------
.PHONY: db-ui
db-ui:
	@echo "Launching pgweb on http://localhost:8081"
	@# Attach to same network and connect to the container by name (no host-port headaches)
	docker run --rm --network $(NETWORK) -p 8081:8081 sosedoff/pgweb \
	  --bind=0.0.0.0 --listen=8081 \
	  --url "$(DB_URL_DOCKER)"

.PHONY: supabase-ui
supabase-ui:
	@if [ -z "$(SUPABASE_URL)" ]; then echo "Set SUPABASE_URL=postgres://...sslmode=require"; exit 1; fi
	docker run --rm -p 8081:8081 -e DATABASE_URL="$(SUPABASE_URL)" sosedoff/pgweb

.PHONY: psql
psql:
	docker run -it --rm --network $(NETWORK) postgres:16 \
	  psql "$(DB_URL_DOCKER)"

# --------- Test runner ---------
.PHONY: test
test:
	@TEST_DATABASE_URL="postgresql+psycopg2://$(DB_USER):$(DB_PASSWORD)@localhost:$(DB_HOST_PORT)/$(DB_NAME)?sslmode=disable" \
	  $(POETRY) run pytest -q

db-rev:
	@DATABASE_URL="$(DB_URL_LOCAL)" poetry run alembic current -v
db-heads:
	@poetry run alembic heads