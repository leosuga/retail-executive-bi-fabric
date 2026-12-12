.PHONY: setup compute build-demo run-local test lint clean

PYTHON ?= python3

setup:
	$(PYTHON) -m pip install -e ".[dev]"

compute:
	$(PYTHON) -m src.cli compute

build-demo:
	$(PYTHON) -m src.cli build-demo

run-local:
	$(PYTHON) -m src.cli run-all

test:
	$(PYTHON) -m pytest tests -q

lint:
	ruff check src tests

clean:
	rm -rf demo/*.html .pytest_cache .ruff_cache
