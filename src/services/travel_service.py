"""Travel planning service using multi-agent coordination."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import ValidationError

from agents.coordinator import TravelCoordinator
from agents.schemas import TravelBudgetRange, TravelQuery, TravelStyle
from models.schemas import ChatRequest


class TravelPlanningService:
    """Service for coordinating multi-agent travel planning."""

    def __init__(self, provider: str | None = None):
        """Initialize the travel planning service."""
        self.coordinator = TravelCoordinator(provider)

    def plan_travel_from_chat(self, chat_request: ChatRequest) -> dict[str, Any]:
        """Convert chat request to travel planning and coordinate agents."""
        try:
            # Parse travel request from natural language
            travel_query = self._parse_travel_request(chat_request.message)

            # Coordinate multi-agent travel planning
            result = self.coordinator.coordinate_travel_planning(
                travel_query=travel_query, session_id=chat_request.session_id
            )

            return result

        except ValidationError as e:
            return {
                "status": "validation_error",
                "error": str(e),
                "session_id": chat_request.session_id,
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "error_type": type(e).__name__,
                "session_id": chat_request.session_id,
            }

    def _parse_travel_request(self, message: str) -> TravelQuery:
        """Parse natural language travel request into structured TravelQuery using LLM.

        Uses intelligent LLM-based extraction instead of brittle keyword matching.
        This approach is scalable, robust, and handles complex natural language.
        """
        try:
            # Use LLM to extract structured information
            return self._llm_extract_travel_info(message)
        except Exception as e:
            # Fallback to default values if LLM extraction fails
            print(f"LLM extraction failed: {e}, using defaults")
            return self._create_default_travel_query(message)

    def _llm_extract_travel_info(self, message: str) -> TravelQuery:
        """Use LLM to extract structured travel information from natural language."""
        from langchain_core.output_parsers import PydanticOutputParser
        from langchain_core.prompts import ChatPromptTemplate

        from core.providers import llm_factory

        # Create parser for structured output
        output_parser = PydanticOutputParser(pydantic_object=TravelQuery)

        # Intelligent extraction prompt
        extraction_prompt = ChatPromptTemplate.from_template(
            """You are an expert travel planning assistant. Extract structured travel information from the user's request.

User Request: "{user_message}"

Extract the following information intelligently:

1. DESTINATION: Identify the primary travel destination. If multiple destinations mentioned, pick the main one.
2. TRAVEL DATES: If specific dates mentioned, use them. Otherwise, suggest dates 2-4 weeks from now.
3. DURATION: Infer trip length from context (default 5 days if not specified).
4. TRAVELERS: Number of people (default 1 if not mentioned).
5. BUDGET_RANGE: Infer from context:
   - "budget", "cheap", "affordable", "low-cost" → budget
   - "luxury", "expensive", "high-end", "premium" → luxury
   - Otherwise → moderate
6. TRAVEL_STYLE: Identify interests from context (can be multiple):
   - Cultural: museums, history, art, architecture, local culture
   - Food-focused: cuisine, restaurants, food tours, culinary
   - Adventure: hiking, sports, outdoor activities
   - Relaxation: spa, beach, rest, peaceful
   - Business: work, meetings, conference
   - Family: kids, family-friendly
7. DIETARY_RESTRICTIONS: Extract any mentioned dietary needs
8. SPECIAL_REQUESTS: Any other specific requirements

Be intelligent about synonyms, implied meanings, and context. For example:
- "Rome" could also be "Italy", "Italian trip", etc.
- "Foodie trip" implies food-focused style
- "Weekend getaway" implies short duration
- "With kids" implies family style

{format_instructions}

Provide a complete, valid TravelQuery object."""
        )

        # Create LLM chain
        llm = llm_factory(self.coordinator.provider)

        prompt_with_format = extraction_prompt.partial(
            format_instructions=output_parser.get_format_instructions()
        )

        chain = prompt_with_format | llm | output_parser

        # Extract structured information
        travel_query = chain.invoke({"user_message": message})

        # Validate and adjust dates if needed
        travel_query = self._validate_and_adjust_dates(travel_query, message)

        return travel_query

    def _validate_and_adjust_dates(
        self, travel_query: TravelQuery, original_message: str
    ) -> TravelQuery:
        """Validate and adjust travel dates to ensure they're reasonable.

        Creates new TravelQuery instance since Pydantic models are immutable.
        """
        from datetime import timedelta

        today = date.today()
        start_date = travel_query.start_date
        end_date = travel_query.end_date

        # Ensure start date is not in the past
        if start_date < today:
            start_date = today + timedelta(days=14)

        # Ensure end date is after start date
        if end_date <= start_date:
            end_date = start_date + timedelta(days=4)  # 5-day trip

        # Ensure trip isn't unreasonably long (> 30 days)
        trip_duration = (end_date - start_date).days
        if trip_duration > 30:
            end_date = start_date + timedelta(days=7)  # Default to 1 week

        # Return new instance with corrected dates (Pydantic models are immutable)
        if start_date != travel_query.start_date or end_date != travel_query.end_date:
            return travel_query.model_copy(
                update={"start_date": start_date, "end_date": end_date}
            )

        return travel_query

    def _create_default_travel_query(self, message: str) -> TravelQuery:
        """Create a sensible default travel query when LLM extraction fails."""
        from datetime import timedelta

        # Default dates: 2 weeks from now, 5-day trip
        start_date = date.today() + timedelta(days=14)
        end_date = start_date + timedelta(days=4)

        return TravelQuery(
            destination="Paris",  # Safe default
            start_date=start_date,
            end_date=end_date,
            travelers=1,
            budget_range=TravelBudgetRange.MODERATE,
            travel_style=[TravelStyle.CULTURAL],
            dietary_restrictions=[],
            special_requests=message,  # Preserve original request for agents
        )

    def get_service_health(self) -> dict[str, Any]:
        """Get health status of travel planning service and all agents."""
        return {
            "service_status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "multi_agent_system": self.coordinator.get_agent_health(),
        }

    def get_service_capabilities(self) -> dict[str, Any]:
        """Get capabilities of the travel planning service."""
        return {
            "service_name": "TravelPlanningService",
            "supported_destinations": [
                "Paris",
                "Tokyo",
                "London",
                "Rome",
                "Barcelona",
            ],  # Expandable
            "supported_travel_styles": [style.value for style in TravelStyle],
            "supported_budget_ranges": [budget.value for budget in TravelBudgetRange],
            "multi_agent_capabilities": self.coordinator.get_capabilities(),
        }
