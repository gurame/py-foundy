# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Development Environment

This is a Python 3.12 AI multi-agent travel planning system built with FastAPI, LangGraph, and LangChain. The project uses Mamba/Conda for environment management with full dependency injection and enterprise-grade patterns.

### Setup Commands

```bash
# Initial setup
mamba env create -f environment.yml
mamba activate py-foundy
pre-commit install

# Start ChromaDB container
docker-compose up -d chromadb

# Or update existing environment
make setup
```

### Running the Application

```bash
# Start the FastAPI server
make run

# Or manually with uvicorn
uvicorn src.app:app --reload --port 8000

# Test the travel planning endpoint
curl -X POST http://localhost:8000/travel/plan \
    -H 'Content-Type: application/json' \
    -d '{"session_id":"demo","message":"Plan a 5-day cultural trip to Tokyo with vegetarian food options","provider":"openai"}'
```

### Development Commands

```bash
# Run all checks (format, lint, type, test, security)
make check

# Individual operations
make format      # Black formatting
make lint        # Ruff linting with auto-fix
make type        # MyPy type checking
make test        # Pytest execution
make sec         # Bandit security scan + Safety vulnerability check
### RAG data ingestion

```bash
# Ensure ChromaDB container is running
docker-compose up -d chromadb

# Ingest documents (will use containerized ChromaDB by default)
PYTHONPATH=src python src/rag/ingest.py --path data

# Check ChromaDB collections
curl -X GET http://localhost:8001/api/v1/collections
```
```

## Architecture Overview

### Core Components

- **FastAPI App** (`src/app.py`) - Production-grade web server with health checks, travel planning, and observability
- **Multi-Agent System** (`src/agents/`) - Specialized agents for culture, gastronomy, logistics, itinerary, and storytelling
- **Travel Coordinator** (`src/agents/coordinator.py`) - LangGraph-based orchestration with bounded execution and resource limits
- **Travel Service** (`src/services/travel_service.py`) - Business logic with natural language parsing and agent coordination
- **Dependency Container** (`src/core/container.py`) - Professional DI container with lifecycle management
- **Provider Factory** (`src/core/providers.py`) - Multi-LLM abstraction supporting OpenAI, Anthropic, and Google models

### Multi-Agent Architecture

The system follows a sophisticated multi-agent orchestration pattern:
1. **Request Parsing** - Natural language to structured TravelQuery using LLM extraction
2. **Agent Coordination** - Parallel execution of specialized agents:
   - **Culture Agent** - Cultural insights, customs, events, language tips
   - **Gastronomy Agent** - Food recommendations, dietary restrictions, culinary experiences
   - **Logistics Agent** - Flights, accommodations, transport, visa requirements
   - **Itinerary Agent** - Day-by-day planning with optimization and seasonal considerations
   - **Story Agent** - Narrative elements and memorable experience suggestions
3. **Response Synthesis** - Intelligent combination of agent outputs into comprehensive travel plans

### Memory & Persistence

- **SQLite Chat History** - SQLChatMessageHistory with per-session persistence
- **ChromaDB Vector Store** - Document embeddings in containerized ChromaDB (port 8001)
- **Configuration** - Pydantic Settings with `.env` file support
- **Container Persistence** - ChromaDB data persisted in Docker volumes

### Tool Integration

- **Travel Tools** (`src/tools/travel_tools.py`) - Comprehensive destination research and recommendations
- **Logistics Tools** (`src/tools/logistics_tools.py`) - Flight search, accommodations, transport, visa requirements
- **Itinerary Tools** (`src/tools/itinerary_tools.py`) - Activity planning, seasonal optimization, day-by-day scheduling
- **Story Tools** (`src/tools/story_tools.py`) - Narrative generation, memory creation, experience enhancement
- **RAG Retrieval** (`src/rag/retriever.py`) - Semantic search over travel knowledge base

## Configuration

Required environment variables in `.env`:
- `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY` - Provider credentials  
- `LLM_PROVIDER` - Default provider: "openai", "anthropic", or "google"
- `SQLITE_PATH` - Database file path (default: `./ai-agent.db`)
- `CHROMA_USE_LOCAL` - Use local ChromaDB (true) or container mode (false, default)
- `CHROMA_HOST` - ChromaDB host (default: "localhost")
- `CHROMA_PORT` - ChromaDB port (default: 8001)
- `VECTORSTORE_PATH` - Local storage directory (only used when `CHROMA_USE_LOCAL=true`)

Model configurations are preset in `src/core/config.py` with sensible defaults.

## Key Implementation Patterns

### Provider Switching
The system supports runtime provider switching via the `provider` field in chat requests, falling back to `LLM_PROVIDER` environment variable.

### Simple Tool Routing
Tool selection uses basic heuristics rather than LLM function calling:
- Math operations detected by "calc(" or arithmetic symbols
- Search triggered by keywords like "search", "look up", "google"
- RAG retrieval triggered by "document", "explain", "policy", etc.

### Memory Integration
Each session maintains persistent chat history in SQLite, automatically loaded but not currently integrated into the graph context (setup for future expansion).

## Testing & Quality

- **Pre-commit Hooks** - Black, Ruff, MyPy, Bandit, Pytest with automatic enforcement
- **Comprehensive Tests** - Multi-agent system tests with 12+ passing tests covering agents, services, and coordination
- **Type Safety** - 100% MyPy compliance with strict type checking (0 errors)
- **Code Quality** - Ruff linting with all rules passing, Black formatting enforced
- **Security Scanning** - Bandit for code analysis, Safety for dependency vulnerabilities
- **Coverage Reporting** - pytest-cov with HTML reports and coverage thresholds

## Data Ingestion

RAG documents are ingested from `.txt` and `.md` files using:
- RecursiveCharacterTextSplitter (1000 chars, 150 overlap)
- OpenAI embeddings (text-embedding-3-large)
- ChromaDB vector store with container-based persistence

Run `PYTHONPATH=src python src/rag/ingest.py --path <data_directory>` to process documents.

## Container Infrastructure

### ChromaDB Service
The system uses containerized ChromaDB for vector storage:
- **Image**: `chromadb/chroma:0.5.20`
- **Port**: 8001 (mapped from container port 8000)
- **Volume**: `chromadb_data` for persistent storage
- **Health Check**: `/api/v1/heartbeat` endpoint

### Container Management
```bash
# Start ChromaDB
docker-compose up -d chromadb

# Check status
docker-compose ps

# View logs
docker-compose logs chromadb

# Stop services
docker-compose down

# Remove data (destructive)
docker-compose down -v
```
