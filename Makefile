.PHONY: setup check format lint type test sec run dev prod install clean logs help

# Variables
APP_MODULE := src.app:app
ENV_NAME := py-foundy
HOST := 0.0.0.0
PORT := 8000
MAMBA := /opt/homebrew/Caskroom/miniconda/base/bin/mamba
ENV_BIN := /opt/homebrew/Caskroom/miniconda/base/envs/py-foundy/bin
PYTHON_BIN := $(ENV_BIN)/python
MAMBA_FLAGS := --override-channels

# Default target
help: ## Show this help message
	@echo "Available commands:"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "\033[36m%-20s\033[0m %s\n", "Target", "Description"} /^[a-zA-Z_-]+:.*?##/ { printf "\033[36m%-20s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""
	@echo "Environment: $(ENV_NAME)"
	@echo "App Module: $(APP_MODULE)"

install: ## Install dependencies and setup environment
	$(MAMBA) env create -f environment.yml || \
	$(MAMBA) env update -f environment.yml

setup: install ## Alias for install + pre-commit setup
	$(ENV_BIN)/pre-commit install

# Development Commands
run: ## Run the application in development mode
	@echo "🚀 Starting AI Travel Planning System..."
	@echo "📍 Server will be available at http://$(HOST):$(PORT)"
	@echo "📋 API docs at http://$(HOST):$(PORT)/docs"
	@echo "🔄 Hot reload enabled"
	@echo ""
	$(MAMBA) run -n $(ENV_NAME) uvicorn $(APP_MODULE) --host $(HOST) --port $(PORT) --reload

dev: run ## Alias for run (development mode)

prod: ## Run the application in production mode
	@echo "🚀 Starting in PRODUCTION mode..."
	ENVIRONMENT=production $(MAMBA) run -n $(ENV_NAME) uvicorn $(APP_MODULE) --host $(HOST) --port $(PORT) --workers 4

logs: ## Show recent application logs (if using systemd or docker)
	@echo "📋 Recent application logs:"
	@echo "Note: Configure your production logging system"
	# tail -f /var/log/ai-travel-planning/app.log

# Code Quality
check: format lint type test sec ## Run all quality checks

format: ## Format code with Black
	@echo "🎨 Formatting code..."
	$(ENV_BIN)/black src

lint: ## Lint code with Ruff (auto-fix enabled)
	@echo "🔍 Linting code..."
	$(ENV_BIN)/ruff check src --fix

type: ## Type check with MyPy
	@echo "🔬 Type checking..."
	$(ENV_BIN)/mypy src

test: ## Run tests with pytest
	@echo "🧪 Running tests..."
	$(ENV_BIN)/pytest -v

test-cov: ## Run tests with coverage report
	@echo "🧪 Running tests with coverage..."
	$(ENV_BIN)/pytest --cov=src --cov-report=html --cov-report=term-missing

sec: ## Security scanning with bandit and safety
	@echo "🔒 Running security checks..."
	$(ENV_BIN)/bandit -r src -f json -o security-report.json || true
	$(ENV_BIN)/safety check --json || true
	@echo "Security checks completed"

# Data Operations
ingest: chroma-start ## Ingest RAG data from ./data directory (requires ChromaDB)
	@echo "📚 Ingesting RAG data..."
	@mkdir -p data
	PYTHONPATH=src $(PYTHON_BIN) src/rag/ingest.py --path data

# Utilities
clean: ## Clean temporary files and caches
	@echo "🧹 Cleaning temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + || true
	find . -name "*.pyc" -delete || true
	find . -name "*.pyo" -delete || true
	rm -f security-report.json safety-report.json || true

shell: ## Open a shell in the conda environment
	$(MAMBA) run -n $(ENV_NAME) bash

info: ## Show environment and project information
	@echo "📋 Project Information:"
	@echo "Environment: $(ENV_NAME)"
	@echo "App Module: $(APP_MODULE)"
	@echo "Host: $(HOST)"
	@echo "Port: $(PORT)"
	@echo ""
	@echo "📦 Environment Status:"
	$(MAMBA) list -n $(ENV_NAME) | grep -E "(fastapi|langchain|opentelemetry|structlog)" || echo "Environment not found - run 'make setup'"

# Development shortcuts
quick-check: format lint type ## Quick code quality check (no tests)

restart: clean run ## Clean and restart application

# ChromaDB Management
chroma-start: ## Start ChromaDB container
	@echo "🐳 Starting ChromaDB container..."
	docker-compose up -d chromadb
	@sleep 5
	@echo "📊 Checking ChromaDB health..."
	curl -f http://localhost:8001/api/v1/heartbeat || echo "❌ ChromaDB not ready yet"

chroma-stop: ## Stop ChromaDB container
	@echo "🛑 Stopping ChromaDB container..."
	docker-compose stop chromadb

chroma-logs: ## View ChromaDB logs
	docker-compose logs chromadb

chroma-status: ## Check ChromaDB status
	docker-compose ps chromadb
	@echo "📊 ChromaDB collections:"
	curl -s http://localhost:8001/api/v1/collections | $(PYTHON_BIN) -m json.tool || echo "❌ ChromaDB not accessible"

