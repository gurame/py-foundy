"""Multi-agent travel planning system.

This package contains specialized travel agents:
- CultureAgent: Cultural insights and destination expertise
- GastronomyAgent: Local food and restaurant recommendations
- LogisticsAgent: Transportation and accommodation planning
- ItineraryAgent: Coordinated itinerary assembly
- StoryAgent: Travel narrative generation

Architecture follows AI Rule 20 for multi-agent orchestration with:
- Structured messaging via Pydantic models
- Planner-Executor-Critic pattern
- Coordinating agent for routing and dependency management
- Bounded lifetimes and resource limits
- Observable communication channels
"""
