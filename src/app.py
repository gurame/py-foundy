from __future__ import annotations

import time
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

from dependency_injector.wiring import Provide, inject
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi_problem_details import ProblemException
from fastapi_problem_details.error_handlers import init_app
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from core.config import settings
from core.container import ApplicationContainer, init_container, shutdown_container
from core.errors import (
    AgentError,
    LLMProviderError,
    problem_detail_handler,
)
from core.observability import get_logger, get_meter, get_tracer, init_observability
from models.schemas import ChatRequest

# Initialize observability first
logger = get_logger(__name__)
tracer = get_tracer(__name__)
meter = get_meter(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

# Metrics
request_counter = meter.create_counter(
    name="http_requests_total", description="Total HTTP requests"
)
request_duration = meter.create_histogram(
    name="http_request_duration_seconds", description="HTTP request duration in seconds"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan with production-grade initialization."""
    # Startup
    with tracer.start_as_current_span("application_startup"):
        logger.info(
            "Starting AI Travel Planning System",
            version="0.1.0",
            environment=settings.ENVIRONMENT,
        )

        # Initialize observability
        init_observability()
        logger.info("Observability initialized")

        # Initialize DI container
        init_container()
        logger.info("Dependency injection container initialized")

        # Instrument FastAPI
        FastAPIInstrumentor.instrument_app(app)
        logger.info("FastAPI instrumentation enabled")

        logger.info(
            "Application startup complete", host=settings.HOST, port=settings.PORT
        )

    yield

    # Shutdown
    with tracer.start_as_current_span("application_shutdown"):
        logger.info("Shutting down AI Travel Planning System")
        shutdown_container()
        logger.info("Shutdown complete")


# Create FastAPI app with production configuration
app = FastAPI(
    title="AI Multi-Agent Travel Planning System",
    version="0.1.0",
    description="Production-grade AI conversational travel planning with specialized agents for culture, gastronomy, logistics, itinerary, and storytelling.",
    lifespan=lifespan,
    docs_url="/docs"
    if not settings.is_production
    else None,  # Disable docs in production
    redoc_url="/redoc" if not settings.is_production else None,
    openapi_url="/openapi.json" if not settings.is_production else None,
)

# Add production middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]
    if settings.ENVIRONMENT == "development"
    else ["yourdomain.com"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

app.add_middleware(SlowAPIMiddleware)


# Add custom middleware for request tracking
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add request tracking and metrics."""
    start_time = time.time()

    # Generate request ID for tracing
    request_id = str(hash(f"{request.url}{start_time}"))[-8:]

    with tracer.start_as_current_span(
        "http_request",
        attributes={
            "http.method": request.method,
            "http.url": str(request.url),
            "http.request_id": request_id,
        },
    ):
        response = await call_next(request)

        # Calculate duration
        duration = time.time() - start_time

        # Add headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(duration)

        # Record metrics
        request_counter.add(
            1, {"method": request.method, "endpoint": str(request.url.path)}
        )
        request_duration.record(
            duration, {"method": request.method, "status": response.status_code}
        )

        # Log request
        logger.info(
            "Request completed",
            method=request.method,
            path=str(request.url.path),
            status_code=response.status_code,
            duration=duration,
            request_id=request_id,
        )

        return response


# Install problem details globally (handles all HTTP exceptions)
init_app(app)

# Add custom error handlers
app.add_exception_handler(ProblemException, problem_detail_handler)


# Rate limiting handler
async def rate_limit_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle rate limit exceeded errors."""
    logger.warning(
        "Rate limit exceeded",
        path=str(request.url.path),
        client_ip=get_remote_address(request),
        method=request.method,
    )

    problem_data = {
        "type": "/errors/rate-limit",
        "title": "Rate Limit Exceeded",
        "status": 429,
        "detail": "Too many requests. Please try again later.",
        "instance": str(request.url.path),
    }

    return JSONResponse(
        status_code=429,
        content=problem_data,
        headers={"Content-Type": "application/problem+json"},
    )


app.add_exception_handler(RateLimitExceeded, rate_limit_handler)


# Health endpoints
@app.get("/health", tags=["Health"])
def health_check():
    """Basic health check endpoint."""
    with tracer.start_as_current_span("health_check"):
        return {
            "status": "healthy",
            "timestamp": time.time(),
            "version": "0.1.0",
            "environment": settings.ENVIRONMENT,
        }


@app.get("/health/detailed", tags=["Health"])
@inject
def detailed_health(
    travel_service=Provide[ApplicationContainer.travel_service],
):
    """Detailed health check including all agents."""
    with tracer.start_as_current_span("detailed_health_check"):
        try:
            health_data = travel_service.get_service_health()
            logger.info("Health check completed", status="healthy")
            return health_data
        except Exception as e:
            logger.error("Health check failed", error=str(e))
            raise AgentError("Health check failed", "system") from e


@app.get("/capabilities", tags=["System"])
@inject
def get_capabilities(
    travel_service=Provide[ApplicationContainer.travel_service],
):
    """Get system capabilities including all agent capabilities."""
    with tracer.start_as_current_span("get_capabilities"):
        try:
            capabilities = travel_service.get_service_capabilities()
            logger.info("Capabilities retrieved successfully")
            return capabilities
        except Exception as e:
            logger.error("Failed to get capabilities", error=str(e))
            raise AgentError("Failed to retrieve capabilities", "system") from e


@app.post("/travel/plan", tags=["Travel Planning"])
@inject
@limiter.limit(settings.RATE_LIMIT)
async def plan_travel(
    request: Request,
    req: ChatRequest,
    travel_service=Provide[ApplicationContainer.travel_service],
):
    """Multi-agent travel planning endpoint.

    Processes natural language travel requests and coordinates
    multiple specialized agents to create comprehensive travel plans.

    ## Request Example
    ```json
    {
        "session_id": "user123",
        "message": "Plan a 5-day cultural trip to Tokyo with vegetarian food options",
        "provider": "openai"
    }
    ```

    ## Response
    Returns comprehensive travel plan with:
    - Cultural insights and recommendations
    - Vegetarian food options and restaurants
    - Day-by-day itinerary with optimized routing
    - Logistics information (transport, accommodation)
    - Storytelling suggestions for memorable experiences
    """
    with tracer.start_as_current_span(
        "travel_planning",
        attributes={
            "session_id": req.session_id,
            "provider": req.provider or "default",
            "message_length": len(req.message),
        },
    ) as span:
        logger.info(
            "Travel planning request started",
            session_id=req.session_id,
            provider=req.provider,
            message_preview=req.message[:100] + "..."
            if len(req.message) > 100
            else req.message,
        )

        try:
            result = travel_service.plan_travel_from_chat(req)

            span.set_attribute("success", True)
            logger.info(
                "Travel planning completed successfully",
                session_id=req.session_id,
                agents_used=result.get("completed_agents", []),
                execution_time=result.get("execution_time", 0.0),
            )

            return JSONResponse(content=result)

        except Exception as e:
            span.set_attribute("success", False)
            span.set_attribute("error", str(e))

            logger.error(
                "Travel planning failed",
                session_id=req.session_id,
                error=str(e),
                error_type=type(e).__name__,
            )

            # Determine the appropriate error type
            if "API key" in str(e) or "provider" in str(e).lower():
                raise LLMProviderError(
                    f"LLM provider error: {str(e)}", req.provider or "unknown"
                ) from e
            else:
                raise AgentError(
                    f"Travel planning failed: {str(e)}", "coordinator"
                ) from e


@app.get("/travel/agents/health", tags=["Health"])
@inject
def get_agent_health(
    travel_service=Provide[ApplicationContainer.travel_service],
):
    """Get health status of all travel planning agents."""
    with tracer.start_as_current_span("agent_health_check"):
        try:
            health_data = travel_service.get_service_health()
            agent_health = health_data.get("multi_agent_system", {})

            logger.info("Agent health check completed")
            return agent_health

        except Exception as e:
            logger.error("Agent health check failed", error=str(e))
            raise AgentError("Agent health check failed", "system") from e
