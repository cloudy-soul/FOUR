PYTHON ?= .venv/bin/python
export PYTHONPATH := src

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
