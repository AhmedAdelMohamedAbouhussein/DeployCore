.PHONY: help up up-ai down logs status test lint db-migrate

COMPOSE := docker compose -f platform/compose/docker-compose.yml

help:
	@echo "DeployCore Monorepo Commands:"
	@echo "  make up          Start core local stack (Postgres, Redis, NATS)"
	@echo "  make up-ai       Start core local stack + Ollama (AI profile)"
	@echo "  make down        Stop local infrastructure stack"
	@echo "  make logs        Tail local stack logs"
	@echo "  make status      Show local stack status"
	@echo "  make test        Run all tests"
	@echo "  make lint        Run linters across apps and contracts"
	@echo "  make db-migrate  Run PostgreSQL module schema migrations"

up:
	$(COMPOSE) up -d

up-ai:
	$(COMPOSE) --profile ai up -d

down:
	$(COMPOSE) --profile ai down

logs:
	$(COMPOSE) --profile ai logs -f

status:
	$(COMPOSE) --profile ai ps

test:
	node --test apps/pipeline-worker/src/renderer/manifestRenderer.test.mjs apps/control-api/src/secrets/crypto.test.mjs apps/control-api/src/identity/jwt.test.mjs test/wave2.test.mjs test/wave3.test.mjs test/wave4.test.mjs
	python3 -m unittest discover -s apps/ai-service/tests -v

lint:
	@echo "No linters configured yet."

db-migrate:
	@echo "No migrations configured yet (init schemas load automatically on first Postgres boot)."
