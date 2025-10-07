"""
Production-grade error handling with RFC 7807 Problem Details.

Uses fastapi-problem-details library for robust RFC 7807 implementation.
Follows enterprise patterns for consistent error responses.
"""

from __future__ import annotations

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi_problem_details import ProblemException

from core.observability import get_logger

logger = get_logger(__name__)


class TravelPlanningError(ProblemException):
    """Base exception for travel planning errors using robust Problem Details."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        error_type: str = "about:blank",
        title: str | None = None,
        instance: str | None = None,
        **extensions,
    ):
        super().__init__(
            status=status_code,
            title=title or self._get_default_title(status_code),
            detail=detail,
            type=error_type,
            instance=instance,
            **extensions,
        )

    def _get_default_title(self, status_code: int) -> str:
        """Get default title for status code."""
        titles = {
            400: "Bad Request",
            401: "Unauthorized",
            403: "Forbidden",
            404: "Not Found",
            422: "Validation Error",
            429: "Too Many Requests",
            500: "Internal Server Error",
            502: "Bad Gateway",
            503: "Service Unavailable",
            504: "Gateway Timeout",
        }
        return titles.get(status_code, "Error")


class ValidationError(TravelPlanningError):
    """Validation error."""

    def __init__(self, detail: str, field: str | None = None):
        kwargs = {"field": field} if field else {}
        super().__init__(
            status_code=422,
            detail=detail,
            error_type="/errors/validation",
            title="Validation Error",
            **kwargs,
        )


class LLMProviderError(TravelPlanningError):
    """LLM provider error."""

    def __init__(self, detail: str, provider: str):
        super().__init__(
            status_code=502,
            detail=detail,
            error_type="/errors/llm-provider",
            title="LLM Provider Error",
            provider=provider,
        )


class RateLimitError(TravelPlanningError):
    """Rate limit exceeded error."""

    def __init__(self, detail: str = "Rate limit exceeded"):
        super().__init__(
            status_code=429,
            detail=detail,
            error_type="/errors/rate-limit",
            title="Rate Limit Exceeded",
        )


class AgentError(TravelPlanningError):
    """Agent processing error."""

    def __init__(self, detail: str, agent_type: str):
        super().__init__(
            status_code=500,
            detail=detail,
            error_type="/errors/agent",
            title="Agent Processing Error",
            agent_type=agent_type,
        )


async def problem_detail_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Enhanced problem details handler with structured logging.

    Uses the robust fastapi-problem-details library handler as base.
    """
    # Handle only ProblemException types
    if not isinstance(exc, ProblemException):
        raise exc

    # Log the error with structured logging
    logger.error(
        "API error occurred",
        error_type=exc.type,
        status=exc.status,
        detail=exc.detail,
        path=str(request.url),
        method=request.method,
        **exc.extra,
    )

    # Return JSON response directly
    return JSONResponse(
        status_code=exc.status,
        content={
            "type": exc.type,
            "title": exc.title,
            "status": exc.status,
            "detail": exc.detail,
            "instance": exc.instance,
            **exc.extra,
        },
        headers={"Content-Type": "application/problem+json"},
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handler for FastAPI HTTPExceptions.

    Converts to RFC 7807 format for consistency.
    """
    problem_data = {
        "type": "about:blank",
        "title": "HTTP Error",
        "status": exc.status_code,
        "detail": exc.detail,
        "instance": str(request.url),
    }

    logger.error(
        "HTTP exception occurred",
        status=exc.status_code,
        detail=exc.detail,
        path=str(request.url),
        method=request.method,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=problem_data,
        headers={"Content-Type": "application/problem+json"},
    )


async def validation_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """
    Handler for Pydantic validation errors.

    Converts validation errors to structured Problem Details.
    """
    # Import here to avoid circular imports
    from fastapi.exceptions import RequestValidationError

    if isinstance(exc, RequestValidationError):
        errors = []
        for error in exc.errors():
            errors.append(
                {
                    "field": ".".join(str(x) for x in error["loc"]),
                    "message": error["msg"],
                    "type": error["type"],
                }
            )

        problem_data = {
            "type": "/errors/validation",
            "title": "Request Validation Error",
            "status": 422,
            "detail": "The request contains invalid data",
            "instance": str(request.url),
            "validation_errors": errors,
        }

        logger.error(
            "Validation error occurred",
            errors=errors,
            path=str(request.url),
            method=request.method,
        )

        return JSONResponse(
            status_code=422,
            content=problem_data,
            headers={"Content-Type": "application/problem+json"},
        )

    # Fallback for other validation errors
    problem_data = {
        "type": "/errors/validation",
        "title": "Validation Error",
        "status": 422,
        "detail": str(exc),
        "instance": str(request.url),
    }

    return JSONResponse(
        status_code=422,
        content=problem_data,
        headers={"Content-Type": "application/problem+json"},
    )
