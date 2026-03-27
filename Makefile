# ===========================================
# Variables
# ===========================================







# ===========================================
# Default Target - Show available commands
# ===========================================

.PHONY: help

help:
	@echo ""
	@echo "Available Make Commands:"
	@echo "-------------------------------------------"
	@echo ""
	@echo "make help       -> Show this help message"
	@echo ""
	@echo "make venv       -> Check virtual environment is activated"
	@echo "make install    -> Install project and dev dependencies"
	@echo ""
	@echo "make lint       -> Run Ruff lint checks"
	@echo "make format     -> Format code with Ruff"
	@echo "make test       -> Run tests with pytest"
	@echo ""
	@echo "-------------------------------------------"
	@echo ""





# ===========================================
# VENV Commands
# ===========================================

.PHONY: venv install

venv:
	@if [ -z "$$VIRTUAL_ENV" ]; then \
		echo "⚠️  Venv not activated"; \
		exit 1; \
	else \
		echo "✅ Activated: $$VIRTUAL_ENV"; \
	fi

install: venv
	@echo "Installing project and dev dependencies..."
	@pip install --upgrade pip
	@pip install -e ".[dev]"





# ===========================================
# Dev Commands
# ===========================================

.PHONY: clean lint format test

lint: install
	@ruff check . --fix

format: install
	@ruff format .

test: install
	@pytest