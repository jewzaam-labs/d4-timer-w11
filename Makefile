.PHONY: check help install install-dev install-no-deps uninstall clean format test-format test-lint test-typecheck test-unit test-verbose test-coverage run run-debug

PACKAGE_NAME ?= d4_timer
PROJECT_NAME ?= d4-timer

VENV_DIR ?= .venv
ifeq ($(OS),Windows_NT)
    PYTHON ?= $(VENV_DIR)/Scripts/python.exe
else
    PYTHON ?= $(VENV_DIR)/bin/python
endif

# Interpreter that bootstraps the venv. CI overrides it with `python` so the venv
# uses the interpreter installed by setup-python.
PY_SYS ?= python3

check: test-format test-lint test-typecheck test-unit test-coverage  ## Run the full read-only quality gate (default)

.DEFAULT_GOAL := check

help:  ## Show available targets
	@grep -hE '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "%-20s %s\n", $$1, $$2}'

$(PYTHON):
	$(PY_SYS) -m venv $(VENV_DIR)

install: $(PYTHON)  ## Install the package into the local venv
	$(PYTHON) -m pip install .

install-dev: $(PYTHON)  ## Editable install with dev extras
	$(PYTHON) -m pip install -e ".[dev]"

install-no-deps: $(PYTHON)  ## Editable install without dependencies
	$(PYTHON) -m pip install -e . --no-deps

uninstall: $(PYTHON)  ## Uninstall from the local venv
	$(PYTHON) -m pip uninstall -y $(PROJECT_NAME)

clean:  ## Remove build artifacts and caches
	rm -rf build/ dist/ *.egg-info
	find . -type d -name __pycache__ -not -path "./$(VENV_DIR)/*" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -not -path "./$(VENV_DIR)/*" -delete 2>/dev/null || true
	rm -rf .pytest_cache .mypy_cache .coverage htmlcov

format: install-dev  ## Rewrite sources with black
	$(PYTHON) -m black $(PACKAGE_NAME)/ tests/

test-format: install-dev  ## Check formatting (fails if black would change files)
	$(PYTHON) -m black --check $(PACKAGE_NAME)/ tests/

test-lint: install-dev  ## Lint with flake8
	$(PYTHON) -m flake8 $(PACKAGE_NAME)/ tests/

test-typecheck: install-dev  ## Type check with mypy
	$(PYTHON) -m mypy $(PACKAGE_NAME)/

test-unit: install-dev  ## Run tests
	$(PYTHON) -m pytest

test-verbose: install-dev  ## Run tests with verbose output
	$(PYTHON) -m pytest -v

test-coverage: install-dev  ## Run tests with the coverage gate (fail_under in pyproject.toml)
	$(PYTHON) -m pytest --cov=$(PACKAGE_NAME) --cov-report=term-missing

run: install-dev  ## Start the app
	$(PYTHON) -m $(PACKAGE_NAME)

run-debug: install-dev  ## Start the app with debug logging
	$(PYTHON) -m $(PACKAGE_NAME) --debug
