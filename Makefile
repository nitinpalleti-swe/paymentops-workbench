SHELL := /bin/bash

.PHONY: setup dev-web dev-api dev-ai db-up db-down test test-web test-api test-ai smoke health

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -r services/ai/requirements-dev.txt
	npm --prefix apps/web install

dev-web:
	npm --prefix apps/web run dev

dev-api:
	cd services/api && mvn spring-boot:run

dev-ai:
	.venv/bin/python -m uvicorn app.main:app --app-dir services/ai --reload --port 8000

db-up:
	docker compose up -d postgres

db-down:
	docker compose down

test: test-web test-api test-ai

test-web:
	npm --prefix apps/web run build

test-api:
	cd services/api && mvn test

test-ai:
	cd services/ai && ../../.venv/bin/python -m pytest tests

smoke:
	./scripts/smoke.sh

health:
	curl --fail --silent http://localhost:8000/health
	@echo
	curl --fail --silent http://localhost:8080/actuator/health
	@echo
