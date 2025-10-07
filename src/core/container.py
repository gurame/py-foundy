"""
Dependency Injection Container using dependency-injector library.

Follows enterprise patterns similar to .NET built-in DI container.
Provides singleton lifecycle, lazy loading, and configuration support.
"""

from __future__ import annotations

from dependency_injector import containers, providers

from core.config import settings
from memory.history import ensure_db
from services.travel_service import TravelPlanningService


class ApplicationContainer(containers.DeclarativeContainer):
    """Main application container for dependency injection."""

    # Configuration provider
    config = providers.Configuration()

    # Infrastructure providers (singleton lifecycle)
    database = providers.Resource(
        ensure_db,
    )

    # Core services (singleton lifecycle)
    travel_service = providers.Singleton(
        TravelPlanningService,
        provider=config.llm_provider,
    )


# Global container instance
container = ApplicationContainer()

# Configure the container with settings
container.config.from_dict(
    {
        "llm_provider": settings.LLM_PROVIDER,
    }
)


def init_container() -> None:
    """Initialize the DI container and wire dependencies."""
    container.wire(
        modules=[
            "app",
            "services.travel_service",
            "agents.coordinator",
        ]
    )


def shutdown_container() -> None:
    """Shutdown container and cleanup resources."""
    container.shutdown_resources()
    container.unwire()
