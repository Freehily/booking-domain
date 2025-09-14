# =======================
# Config
# =======================
DOCKER        ?= docker
POETRY        ?= poetry

NETWORK       ?= booking-net
DB_CONTAINER  ?= booking-db
DB_IMAGE      ?= postgis/postgis:16-3.4
PGWEB_PORT    ?= 8081

# host:container
DB_HOST_PORT  ?= 5433
DB_NAME       ?= booking_test
DB_USER       ?= postgres
DB_PASSWORD   ?= postgres

# Local URLs
DB_URL_LOCAL   := postgresql+psycopg2://$(DB_USER):$(DB_PASSWORD)@localhost:$(DB_HOST_PORT)/$(DB_NAME)?sslmode=disable
DB_URL_DOCKER  := postgres://$(DB_USER):$(DB_PASSWORD)@$(DB_CONTAINER):5432/$(DB_NAME)?sslmode=disable

# =======================
# Load .env (optional) for Supabase PG_* vars
# =======================
ifneq (,$(wildcard .env))
include .env
# export all keys from .env to the environment (simple parser)
export $(shell sed -n 's/^\([A-Za-z_][A-Za-z0-9_]*\)=.*/\1/p' .env)
endif

# Build a Supabase URL from .env if SUPABASE_URL is not provided explicitly
SUPABASE_URL_FROM_ENV := postgresql+psycopg2://$(PG_USER):$(PG_PASSWORD)@$(PG_HOST):$(PG_PORT)/$(PG_DATABASE)?sslmode=require

# Active profile: local | supabase
PROFILE ?= local

ifeq ($(PROFILE),local)
  ACTIVE_DB_URL := $(DB_URL_LOCAL)
else ifeq ($(PROFILE),supabase)
  # If user passes SUPABASE_URL, use it; else compose from .env PG_* values
  ACTIVE_DB_URL := $(if $(SUPABASE_URL),$(SUPABASE_URL),$(SUPABASE_URL_FROM_ENV))
  # Guard: require either SUPABASE_URL or PG_* present
  ifeq ($(ACTIVE_DB_URL),postgresql+psycopg2://:@:/?sslmode=require)
    $(error Missing SUPABASE_URL or .env PG_* variables)
  endif
else
  $(error PROFILE must be 'local' or 'supabase')
endif

# =======================
# Help
# =======================
.DEFAULT_GOAL := help
.PHONY: help
help:
	@echo "Targets (PROFILE=$(PROFILE))"
	@echo "  make db-up           # Start PostGIS in Docker on port $(DB_HOST_PORT)"
	@echo "  make db-wait         # Wait until DB is ready"
	@echo "  make db-down         # Stop & remove DB container"
	@echo "  make db-logs         # Tail DB logs"
	@echo "  make migrate         # Alembic upgrade head (uses ACTIVE_DB_URL)"
	@echo "  make rev m='msg'     # Autogenerate a revision (uses ACTIVE_DB_URL)"
	@echo "  make rev-empty m='msg' # Empty revision (no autogen)"
	@echo "  make db-current      # Show current DB revision"
	@echo "  make db-heads        # Show migration heads"
	@echo "  make db-history      # Show migration history"
	@echo "  make seed            # Seed demo data (uses ACTIVE_DB_URL)"
	@echo "  make count           # Quick row counts"
	@echo "  make test            # Run pytest (defaults to LOCAL DB)"
	@echo "  make db-ui           # Launch pgweb at http://localhost:$(PGWEB_PORT) against Docker DB"
	@echo "  make supabase-ui     # Launch pgweb for Supabase (builds URL from .env if not provided)"
	@echo "  make db-url          # Print the resolved ACTIVE_DB_URL"
	@echo ""
	@echo "Profiles:"
	@echo "  PROFILE=local    (default)"
	@echo "  PROFILE=supabase SUPABASE_URL='postgresql+psycopg2://user:pass@host:5432/db?sslmode=require'"
	@echo "                   or provide PG_HOST/PG_PORT/PG_USER/PG_PASSWORD/PG_DATABASE in .env"

# =======================
# Docker: DB lifecycle
# =======================
.PHONY: db-net
db-net:
	@$(DOCKER) network inspect $(NETWORK) >/dev/null 2>&1 || $(DOCKER) network create $(NETWORK)

.PHONY: db-up
db-up: db-net
	@$(DOCKER) rm -f $(DB_CONTAINER) >/dev/null 2>&1 || true
	$(DOCKER) run -d --name $(DB_CONTAINER) --network $(NETWORK) \
	  -e POSTGRES_PASSWORD=$(DB_PASSWORD) -e POSTGRES_DB=$(DB_NAME) \
	  -p $(strip $(DB_HOST_PORT)):5432 $(DB_IMAGE)

.PHONY: db-down
db-down:
	@$(DOCKER) rm -f $(DB_CONTAINER) >/dev/null 2>&1 || true

.PHONY: db-logs
db-logs:
	$(DOCKER) logs -f $(DB_CONTAINER)

# Wait using pg_isready from an ephemeral postgres:16 container
.PHONY: db-wait
db-wait:
	@echo "Waiting for DB @ $(DB_CONTAINER):5432 ..."
	@until $(DOCKER) run --rm --network $(NETWORK) postgres:16 \
	  pg_isready -h $(DB_CONTAINER) -p 5432 -U $(DB_USER) >/dev/null 2>&1; do \
		sleep 0.5; \
	done
	@echo "DB is ready."

# =======================
# Alembic: migrate & revisions
# =======================
.PHONY: migrate
migrate:
	@echo "Migrating to head → $(ACTIVE_DB_URL)"
	@DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run alembic upgrade head

.PHONY: rev
rev:  ## make rev m="describe change" PROFILE=local|supabase
	@if [ -z "$(m)" ]; then echo 'Usage: make rev m=\"describe change\" [PROFILE=...]'; exit 2; fi
	@echo "Autogenerating revision → $(ACTIVE_DB_URL)"
	@DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run alembic revision -m "$(m)" --autogenerate

.PHONY: rev-empty
rev-empty:
	@if [ -z "$(m)" ]; then echo 'Usage: make rev-empty m=\"describe change\"'; exit 2; fi
	@echo "Creating empty revision → $(ACTIVE_DB_URL)"
	@DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run alembic revision -m "$(m)"

.PHONY: db-current
db-current:
	@DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run alembic current -v

.PHONY: db-heads
db-heads:
	@$(POETRY) run alembic heads

.PHONY: db-history
db-history:
	@$(POETRY) run alembic history -v

.PHONY: downgrade
downgrade:
	@REVISION=${rev:-"-1"}; \
	echo "Downgrading to $${REVISION} → $(ACTIVE_DB_URL)"; \
	DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run alembic downgrade "$${REVISION}"

# =======================
# Seeding & counters
# =======================
.PHONY: seed
seed:
	@echo "Seeding demo data → $(ACTIVE_DB_URL)"
	@DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run booking-cli seed-demo

.PHONY: count
count:
	@DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run booking-cli count

seed-all:
	@echo "Seeding everything"
	@DATABASE_URL="$(ACTIVE_DB_URL)" $(POETRY) run booking-cli seed-all

# =======================
# Browsers / shells
# =======================
.PHONY: db-ui
db-ui:
	@echo "Launching pgweb at http://localhost:$(PGWEB_PORT) (Docker network → $(DB_CONTAINER))"
	$(DOCKER) run --rm --network $(NETWORK) -p $(PGWEB_PORT):8081 sosedoff/pgweb \
	  --bind=0.0.0.0 --listen=8081 \
	  --url "$(DB_URL_DOCKER)"

.PHONY: supabase-ui
supabase-ui:
	@if [ -z "$(SUPABASE_URL)$(PG_HOST)$(PG_USER)$(PG_PASSWORD)$(PG_DATABASE)" ]; then \
		echo "Provide SUPABASE_URL or set PG_* in .env"; exit 1; \
	fi
	$(DOCKER) run --rm -p $(PGWEB_PORT):8081 \
	  -e DATABASE_URL="$(if $(SUPABASE_URL),$(SUPABASE_URL),$(SUPABASE_URL_FROM_ENV))" \
	  sosedoff/pgweb

.PHONY: psql
psql:
	$(DOCKER) run -it --rm --network $(NETWORK) postgres:16 \
	  psql "$(DB_URL_DOCKER)"

# =======================
# Tests
# =======================
# Safe default: run tests against LOCAL DB unless you override TEST_DB_URL
TEST_DB_URL ?= $(DB_URL_LOCAL)

.PHONY: test
test:
	@TEST_DATABASE_URL="$(TEST_DB_URL)" $(POETRY) run pytest -q

# =======================
# Utils
# =======================
.PHONY: db-url
db-url:
	@echo "$(ACTIVE_DB_URL)"
