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





# ===========================================
# DB Commands
# ===========================================

.PHONY: db-shell

db-shell:
	@DB_PATH=$$(python -c "from jobagentmcp.util.config import bootstrap_app_config; print(bootstrap_app_config().db_path)") && \
	if [ ! -f "$$DB_PATH" ]; then \
		echo "❌ Database does not exist: $$DB_PATH"; \
		echo "Run your app first to initialize it."; \
		exit 1; \
	fi && \
	echo "" && \
	echo "SQLite DB: $$DB_PATH" && \
	echo "----------------------------------" && \
	sqlite3 "$$DB_PATH" -cmd ".headers on" -cmd ".mode column"