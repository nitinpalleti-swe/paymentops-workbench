SHELL := /bin/bash

.PHONY: setup dev-web dev-api dev-ai db-up db-down test test-web test-api test-ai smoke health deploy-config deploy-build billing-alert-config policy-ingest policy-check retrieval-check evals-check eval-gate eval-gate-check performance-check recovery-rehearsal release-eval-preflight release-eval-check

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
	docker compose up -d --wait postgres

.PHONY: db-migrate db-seed cases-check
db-migrate:
	python3.12 scripts/database.py migrate

db-seed: db-migrate
	python3.12 scripts/database.py seed

policy-ingest: db-migrate
	python3.12 scripts/policy_ingest.py

policy-check: policy-ingest
	python3.12 scripts/check_policy_ingest.py

retrieval-check: policy-ingest
	python3.12 scripts/check_retrieval.py

evals-check:
	python3.12 evals/generate_v1.py
	python3.12 scripts/check_evals.py

eval-gate:
	python3.12 evals/eval_gate.py --dataset evals/development-v1.jsonl --config evals/configs/paymentops-mock-v1.json --output-dir evals/out/paymentops-mock

eval-gate-check:
	python3.12 scripts/check_eval_gate.py

performance-check:
	python3.12 scripts/check_performance.py

recovery-rehearsal:
	./infra/scripts/rehearse-recovery.sh

release-eval-preflight:
	python3.12 scripts/release_eval_preflight.py --output evals/out/release-evaluation-preflight-v2.json

release-eval-check:
	python3.12 scripts/check_release_eval_preflight.py

cases-check:
	python3.12 scripts/check_cases.py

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

deploy-config:
	@test -f infra/deploy.env || (echo "Copy infra/deploy.env.example to infra/deploy.env first." >&2; exit 2)
	docker compose --env-file infra/deploy.env -f infra/compose.production.yaml config -q

deploy-build: deploy-config
	DEPLOY_ENV_FILE=infra/deploy.env ./infra/scripts/build-images.sh
	curl --fail --silent http://localhost:8080/actuator/health
	@echo

billing-alert-config:
	python3 -m json.tool infra/aws/billing-alert.json >/dev/null
