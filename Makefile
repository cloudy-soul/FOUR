PYTHON ?= .venv/bin/python
export PYTHONPATH := src:.

.PHONY: test demo catalogue check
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
