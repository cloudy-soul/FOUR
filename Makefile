PYTHON ?= .venv/bin/python
export PYTHONPATH := src:.

# Keep bootstrap, migrations and checks ordered even with make -j.
.NOTPARALLEL:
.PHONY: test demo catalogue check db-up db-down migrate ingest train-variant gen-cohort
.DEFAULT_GOAL := test

.venv/.installed: requirements.txt requirements-dev.txt
	@test -x .venv/bin/python || uv venv --seed --python 3.11 .venv
	uv pip install --python .venv/bin/python -r requirements.txt -r requirements-dev.txt
	@touch $@

.env: | .venv/.installed
	$(PYTHON) scripts/init_env.py

db-up: .env
	docker compose up -d --wait

db-down:
	docker compose down

migrate: db-up
	$(PYTHON) -m alembic upgrade head
	$(PYTHON) scripts/provision_roles.py --if-needed
	$(PYTHON) -m alembic current
	$(PYTHON) scripts/check_db.py

ingest train-variant gen-cohort:
	@echo "$@ is planned for a later phase and has no implementation yet." >&2
	@exit 2

test demo catalogue check db-check roles-check eval: .venv/.installed

test:
	$(PYTHON) -m pytest -q

demo:
	$(PYTHON) scripts/rank_demo.py

catalogue:
	$(PYTHON) scripts/try_catalogue.py

check:
	$(PYTHON) scripts/check_imports.py
	$(PYTHON) -m pip check
	$(MAKE) test

.PHONY: db-check
db-check:
	$(PYTHON) scripts/check_db.py

.PHONY: roles-check
roles-check:
	$(PYTHON) scripts/check_roles.py

.PHONY: eval
export CHANGE
eval:
	$(PYTHON) scripts/evaluate.py "$$CHANGE"

.PHONY: lint typecheck ci properties
lint: .venv/.installed
	$(PYTHON) -m ruff check .

typecheck: .venv/.installed
	$(PYTHON) -m mypy

properties: .venv/.installed
	$(PYTHON) -m pytest -q tests/test_properties.py --hypothesis-show-statistics

ci: lint typecheck check

.PHONY: data-check data-register
data-check: .venv/.installed
	$(PYTHON) scripts/check_data.py

data-register: .venv/.installed
	$(PYTHON) scripts/check_data.py --register
