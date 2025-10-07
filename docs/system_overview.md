# AI Multi-Agent Travel Planning System - Comprehensive Overview

## System Description

This is an advanced AI-powered travel planning system that uses **multiple specialized agents** working together to create comprehensive, personalized travel experiences. The system follows **AI Rule 20 compliance** for multi-agent orchestration and implements **best-in-class** architectural patterns.

## Core Architecture

### Multi-Agent Coordination Framework
- **Coordinating Agent**: Orchestrates all specialized agents using structured Pydantic messaging
- **Planner-Executor-Critic Pattern**: Ensures systematic decision-making
- **Bounded Execution**: Each agent has timeout controls and resource limits
- **Observable Communication**: All inter-agent messages are structured and logged
- **Concurrent Processing**: Agents execute in parallel where possible
- **Error Resilience**: Graceful handling of individual agent failures

### Specialized Travel Agents

#### 1. Culture & Destinations Expert Agent
**Purpose**: Provides deep cultural insights and destination expertise
**Specializations**:
- Historical context and cultural significance of destinations
- Local customs, traditions, and social etiquette
- Cultural events, festivals, and seasonal celebrations
- Language basics and respectful communication guidelines
- Sacred sites and cultural sensitivity requirements
- Regional variations and local community insights

**Tools Used**:
- `get_destination_info(query_type="culture")` - Cultural information retrieval
- RAG knowledge base search for cultural contexts
- Structured output via `CultureInsight` Pydantic model

#### 2. Gastronomy Specialist Agent
**Purpose**: Expert in local cuisine and dining experiences
**Specializations**:
- Regional cuisines, signature dishes, and culinary traditions
- Restaurant recommendations across all budget ranges
- Local food markets, street food, and authentic experiences
- Dietary restrictions and food allergy accommodations
- Cooking classes, food tours, and culinary workshops
- Wine, beer, and beverage pairings with local specialties

**Tools Used**:
- `search_restaurants()` - Restaurant search with dietary filters
- `get_destination_info(query_type="culture")` - Food culture context
- RAG knowledge base for culinary information
- Structured output via `GastronomyRecommendation` model

#### 3. Travel Logistics Planner Agent
**Purpose**: Handles all practical travel arrangements
**Specializations**:
- Flight bookings, airline recommendations, routing optimization
- Hotel, hostel, and alternative accommodation options
- Visa requirements, passport validity, travel documentation
- Local transportation systems (metro, bus, taxi, ride-sharing)
- Travel insurance and health/safety requirements
- Budget planning, cost estimation, money-saving strategies

**Tools Used**:
- `search_flights()` - Flight options and pricing
- `find_accommodations()` - Lodging recommendations
- `check_visa_requirements()` - Travel document requirements
- `get_local_transport_info()` - Local mobility options
- `estimate_travel_costs()` - Comprehensive cost breakdowns
- `check_weather_forecast()` - Seasonal planning information

#### 4. Itinerary Assembler Agent (Coming Soon)
**Purpose**: Creates optimized daily travel schedules
**Specializations**:
- Daily activity optimization and scheduling
- Geographic routing and time management
- Activity booking coordination
- Weather-based activity adjustments
- Backup plan development
- Transportation timing coordination

#### 5. Travel Story Writer Agent (Coming Soon)  
**Purpose**: Transforms plans into engaging travel narratives
**Specializations**:
- Personalized travel story creation
- Cultural insights woven into narratives
- Memorable moment identification
- Practical tips embedded in stories
- Day-by-day narrative structuring
- Travel journal template generation

## Technical Implementation

### Backend Framework
- **FastAPI**: Async HTTP API with automatic OpenAPI documentation
- **Python 3.12**: Modern Python with full type annotations
- **Pydantic**: Strict schema validation and structured data models
- **LangGraph**: State machine orchestration for agent workflows
- **LangChain**: LLM integrations and tool abstractions

### AI & LLM Integration
- **Multi-Provider Support**: OpenAI, Anthropic, Google models
- **Runtime Provider Switching**: Configurable per request
- **Structured Outputs**: All agent responses use Pydantic schemas
- **Function Calling**: Tools integrated via LangChain framework
- **Prompt Engineering**: Specialized prompts per agent type

### RAG System (Retrieval-Augmented Generation)
- **Vector Database**: ChromaDB 0.5.20 in containerized deployment
- **Client Mode**: HTTP client connecting to ChromaDB container on port 8001
- **Embeddings**: OpenAI text-embedding-3-large model (3072 dimensions)
- **Document Processing**: RecursiveCharacterTextSplitter (1000 chars, 150 overlap)
- **Knowledge Sources**: System documentation, travel guides, cultural information
- **Collection Management**: 'documents' collection with automatic creation and cleanup
- **Persistence**: Docker volume `chromadb_data` for data durability
- **Health Monitoring**: Heartbeat endpoint at `/api/v1/heartbeat`
- **Configuration Modes**: Support for both containerized and local development

### Data Storage & Memory
- **Chat History**: SQLite with SQLAlchemy for persistent conversations
- **Session Management**: Per-user conversation tracking
- **Agent State**: Coordinated state management across agents
- **Vector Store**: Containerized ChromaDB with Docker volume persistence
- **Container Infrastructure**: ChromaDB service on port 8001 with health monitoring

### Tool Integration
The system uses specialized tools that provide real-time information:

**General Travel Tools**:
- `get_destination_info()` - Destination overviews, weather, attractions, culture
- `get_travel_distances()` - Inter-city travel times and costs
- `check_weather_forecast()` - Seasonal weather patterns and packing advice

**Logistics Tools**:
- `search_flights()` - Flight options with budget filtering
- `find_accommodations()` - Hotels, hostels, and alternatives
- `check_visa_requirements()` - Travel document requirements
- `get_local_transport_info()` - Metro, bus, taxi information
- `estimate_travel_costs()` - Comprehensive trip cost breakdowns

**Gastronomy Tools**:
- `search_restaurants()` - Restaurant search with dietary restrictions
- Cultural food context via destination info tools
- RAG integration for culinary knowledge

## API Endpoints

### Multi-Agent Travel Planning
- `POST /travel/plan` - Main travel planning endpoint using all agents
- `GET /capabilities` - System and agent capabilities
- `GET /health/detailed` - Comprehensive health check
- `GET /travel/agents/health` - Individual agent status

### System Information  
- `GET /health` - Basic system health
- Legacy `POST /chat` - Single-agent backwards compatibility

## Usage Examples

### Basic Travel Planning Request
```json
{
  "session_id": "user123",
  "message": "Plan a 5-day cultural trip to Tokyo with vegetarian food options for 2 people",
  "provider": "openai"
}
```

### Advanced Travel Request
```json
{
  "session_id": "user456", 
  "message": "Budget-friendly food-focused trip to Rome for 3 days with gluten-free options, staying near historic sites",
  "provider": "anthropic"
}
```

## Multi-Agent Response Structure
```json
{
  "session_id": "user123",
  "correlation_id": "uuid-456",
  "status": "completed",
  "completed_agents": ["culture", "gastronomy", "logistics"],
  "execution_time": 15.3,
  "final_recommendations": "# Tokyo Cultural & Culinary Experience...",
  "individual_agent_responses": {
    "culture": {
      "culture_insight": {
        "cultural_highlights": ["Senso-ji Temple", "Meiji Shrine"],
        "local_customs": ["Remove shoes indoors", "Bow greeting"]
      }
    },
    "gastronomy": {
      "gastronomy_recommendation": {
        "signature_dishes": ["Vegetarian Ramen", "Tofu Kaiseki"],
        "restaurant_recommendations": [...]
      }
    },
    "logistics": {
      "logistics_info": {
        "transportation": {...},
        "accommodation": [...],
        "cost_estimates": {...}
      }
    }
  }
}
```

## Key Features

### Intelligent Natural Language Processing
- Advanced LLM-based request parsing (no brittle keyword matching)
- Context-aware information extraction
- Support for complex, multi-faceted travel requests
- Handles synonyms, implications, and nuanced language

### Comprehensive Travel Intelligence
- Cultural sensitivity and respectful travel practices
- Dietary restriction handling across cuisines
- Budget optimization across all price ranges
- Real-time information via specialized tools
- Weather-aware planning recommendations

### Robust System Architecture  
- Circuit breakers and timeout management
- Graceful degradation when agents fail
- Structured error handling and reporting
- Comprehensive logging and observability
- Multi-provider LLM failover support

### Extensible Agent Framework
- Easy addition of new specialized agents
- Tool integration framework for external APIs
- Configurable agent dependencies and execution phases
- Resource limits and concurrent execution control

## Development & Deployment

### Development Environment
```bash
# Environment setup
mamba env create -f environment.yml
mamba activate py-foundy
pre-commit install

# Start container infrastructure
docker-compose up -d chromadb

# Configuration
# Set API keys in .env file:
# OPENAI_API_KEY=your-key
# ANTHROPIC_API_KEY=your-key  
# GOOGLE_API_KEY=your-key
# CHROMA_USE_LOCAL=false
# CHROMA_HOST=localhost
# CHROMA_PORT=8001

# Ingest documents into ChromaDB
PYTHONPATH=src python src/rag/ingest.py --path data

# Run system
uvicorn src.app:app --reload --port 8000
```

## Container Infrastructure

### ChromaDB Service Configuration
- **Image**: `chromadb/chroma:0.5.20`
- **Container Name**: `py-foundy-chromadb`
- **Port Mapping**: `8001:8000` (external:internal)
- **Volume**: `chromadb_data:/chroma/chroma`
- **Network**: `py-foundy-network` (isolated bridge network)
- **Health Check**: Automatic monitoring via `/api/v1/heartbeat`
- **Restart Policy**: `unless-stopped`

### Development Commands
```bash
# Container management
make chroma-start    # Start ChromaDB with health check
make chroma-stop     # Stop ChromaDB container
make chroma-status   # View status and collections
make chroma-logs     # View container logs
make ingest          # Auto-start ChromaDB and ingest documents

# Manual Docker operations
docker-compose up -d chromadb
docker-compose ps
docker-compose logs chromadb
docker-compose down
docker-compose down -v  # Remove volumes (destructive)
```

### Configuration Management
- **Container Mode** (Production): `CHROMA_USE_LOCAL=false`
  - Uses HTTP client to connect to containerized ChromaDB
  - Scalable, isolated, production-ready
  - Persistent data in Docker volumes
  - Health monitoring and restart policies

- **Local Mode** (Development): `CHROMA_USE_LOCAL=true`
  - Direct file system persistence
  - Single-process deployment
  - Suitable for development and testing

### Quality Assurance
- Pre-commit hooks: Black, Ruff, MyPy, Bandit, Pytest
- Comprehensive test suite with 80%+ coverage
- Type checking with strict MyPy configuration  
- Security scanning with Bandit and Safety
- Automated dependency vulnerability checks

### Compliance Standards
- **AI Rules**: Multi-agent orchestration, safety guardrails, structured outputs
- **Python Standards**: PEP 8, type annotations, proper packaging
- **Security**: No eval() usage, input validation, secrets management
- **Quality**: Linting, formatting, testing, documentation

## Future Enhancements

### Phase 2: Complete Agent Suite
- Itinerary Assembler for optimized daily schedules
- Travel Story Writer for personalized narratives  
- Enhanced natural language understanding

### Phase 3: Advanced Features
- OpenTelemetry observability and distributed tracing
- Safety validation and content filtering
- Real-time streaming responses
- Comprehensive evaluation framework

### Phase 4: Production Scale
- Multi-tenant architecture
- External API integrations (booking platforms)
- Mobile app support
- Performance optimization and caching

## Support & Documentation

The system provides comprehensive self-documentation:
- Interactive API docs at `/docs` when running
- Health checks and capability introspection
- Detailed error messages and troubleshooting
- Comprehensive agent status reporting

For system questions, the RAG system can answer queries about:
- System capabilities and features
- Agent specializations and workflows
- API usage and integration
- Architecture and technical details

This documentation is continuously updated and maintained as part of the RAG knowledge base for intelligent system assistance.