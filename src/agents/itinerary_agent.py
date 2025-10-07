"""Itinerary Assembler Agent.

Specializes in:
- Daily activity optimization and scheduling
- Geographic routing and time management
- Activity booking coordination and timing
- Weather-based activity adjustments
- Backup plan development
- Transportation timing coordination between activities
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate

from agents.schemas import (
    AgentCapabilities,
    AgentMessage,
    AgentType,
    MessageType,
    TravelItinerary,
    TravelQuery,
)
from core.providers import llm_factory
from rag.retriever import retrieve
from tools.itinerary_tools import (
    check_opening_hours,
    get_activity_recommendations,
)


class ItineraryAgent:
    """Expert agent for creating optimized daily travel itineraries."""

    def __init__(self, provider: str | None = None):
        """Initialize the itinerary agent."""
        self.agent_type = AgentType.ITINERARY
        self.provider = provider
        self.capabilities = AgentCapabilities(
            agent_type=self.agent_type,
            supported_inputs=[
                "destination",
                "travel_dates",
                "cultural_insights",
                "gastronomy_recommendations",
                "logistics_info",
            ],
            output_format="TravelItinerary",
            max_processing_time=60,
            resource_limits={
                "max_tokens": 4000,
                "max_rag_docs": 6,
                "max_tool_calls": 10,
            },
            dependencies=[AgentType.CULTURE, AgentType.GASTRONOMY, AgentType.LOGISTICS],
        )

        # Itinerary-specific system prompt
        self.system_prompt = """You are an expert travel itinerary planner and schedule optimizer.
Your expertise covers:
- Daily activity scheduling and time optimization
- Geographic routing to minimize travel time
- Activity timing based on opening hours and crowd patterns
- Weather-contingent planning and backup activities
- Budget pacing across the entire trip
- Energy level management (busy vs. relaxed days)
- Transportation coordination between activities
- Meal timing integration with sightseeing
- Local event and festival integration
- Rest and free time allocation

Create comprehensive, realistic itineraries that maximize traveler satisfaction while avoiding fatigue.
Consider walking distances, opening hours, meal times, and natural activity flow.

Always provide backup options for weather or unexpected closures.
Include realistic time estimates and transportation details between activities.

{format_instructions}"""

        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", self.system_prompt),
                (
                    "human",
                    "Destination: {destination}\n"
                    "Travel Dates: {start_date} to {end_date}\n"
                    "Travelers: {travelers} people\n"
                    "Budget Range: {budget_range}\n"
                    "Travel Style: {travel_style}\n\n"
                    "Cultural Insights from Culture Agent:\n{culture_context}\n\n"
                    "Gastronomy Recommendations from Gastronomy Agent:\n{gastronomy_context}\n\n"
                    "Logistics Information from Logistics Agent:\n{logistics_context}\n\n"
                    "Additional Context:\n{additional_context}\n\n"
                    "Please create a detailed, optimized daily itinerary for this trip.",
                ),
            ]
        )

    def process_request(
        self,
        travel_query: TravelQuery,
        correlation_id: str,
        culture_data: dict[Any, Any] | None = None,
        gastronomy_data: dict[Any, Any] | None = None,
        logistics_data: dict[Any, Any] | None = None,
    ) -> AgentMessage:
        """Process travel query and agent data to create optimized itinerary."""
        try:
            # Get additional context from tools and RAG
            additional_context = self._get_itinerary_context(travel_query)

            # Format agent data for context
            culture_context = self._format_culture_context(culture_data or {})
            gastronomy_context = self._format_gastronomy_context(gastronomy_data or {})
            logistics_context = self._format_logistics_context(logistics_data or {})

            # Prepare LLM input
            llm_input = {
                "destination": travel_query.destination,
                "start_date": travel_query.start_date.isoformat(),
                "end_date": travel_query.end_date.isoformat(),
                "travelers": travel_query.travelers,
                "budget_range": travel_query.budget_range.value,
                "travel_style": ", ".join(
                    [style.value for style in travel_query.travel_style]
                ),
                "culture_context": culture_context,
                "gastronomy_context": gastronomy_context,
                "logistics_context": logistics_context,
                "additional_context": additional_context,
            }

            # Create LLM chain
            llm = llm_factory(self.provider)
            output_parser = PydanticOutputParser(pydantic_object=TravelItinerary)

            prompt_with_format = self.prompt_template.partial(
                format_instructions=output_parser.get_format_instructions()
            )

            chain = prompt_with_format | llm | output_parser

            # Generate itinerary
            itinerary = chain.invoke(llm_input)

            # Create response message
            return AgentMessage(
                message_id=str(uuid.uuid4()),
                sender=self.agent_type,
                recipient=AgentType.COORDINATOR,
                message_type=MessageType.RESPONSE,
                correlation_id=correlation_id,
                payload={"travel_itinerary": itinerary.model_dump()},
            )

        except Exception as e:
            # Return error message
            return AgentMessage(
                message_id=str(uuid.uuid4()),
                sender=self.agent_type,
                recipient=AgentType.COORDINATOR,
                message_type=MessageType.ERROR,
                correlation_id=correlation_id,
                payload={"error": str(e), "error_type": type(e).__name__},
            )

    def _get_itinerary_context(self, travel_query: TravelQuery) -> str:
        """Get additional context for itinerary planning."""
        try:
            context_parts = []

            # Get activity recommendations
            try:
                activities = get_activity_recommendations.invoke(
                    {
                        "destination": travel_query.destination,
                        "travel_style": [
                            style.value for style in travel_query.travel_style
                        ],
                        "duration": (
                            travel_query.end_date - travel_query.start_date
                        ).days,
                    }
                )
                context_parts.append(f"ACTIVITY RECOMMENDATIONS:\n{activities}")
            except Exception as e:
                context_parts.append(f"Activity recommendations unavailable: {e}")

            # Check opening hours for major attractions
            try:
                hours_info = check_opening_hours.invoke(
                    {
                        "destination": travel_query.destination,
                        "travel_dates": f"{travel_query.start_date} to {travel_query.end_date}",
                    }
                )
                context_parts.append(f"OPENING HOURS & TIMING:\n{hours_info}")
            except Exception as e:
                context_parts.append(f"Opening hours unavailable: {e}")

            # RAG search for itinerary tips
            try:
                itinerary_keywords = [
                    f"{travel_query.destination} itinerary",
                    f"{travel_query.destination} daily schedule",
                    f"{travel_query.destination} travel tips",
                ]

                rag_docs = []
                for keyword in itinerary_keywords[:2]:
                    docs = retrieve(keyword, k=1)
                    rag_docs.extend(docs)

                if rag_docs:
                    rag_context = "\n\n".join(
                        [
                            f"Travel Guide: {doc.page_content[:300]}..."
                            for doc in rag_docs[:3]
                        ]
                    )
                    context_parts.append(f"TRAVEL GUIDES:\n{rag_context}")

            except Exception as e:
                context_parts.append(f"Travel guide search note: {e}")

            return (
                "\n\n".join(context_parts)
                if context_parts
                else "Limited itinerary context available."
            )

        except Exception as e:
            return f"Error retrieving itinerary context: {e}"

    def _format_culture_context(self, culture_data: dict) -> str:
        """Format culture agent data for itinerary context."""
        if not culture_data:
            return "No cultural insights available."

        try:
            insight = culture_data.get("culture_insight", {})
            formatted = []

            if insight.get("cultural_highlights"):
                formatted.append(
                    f"Must-see cultural sites: {', '.join(insight['cultural_highlights'][:5])}"
                )

            if insight.get("cultural_events"):
                events = insight["cultural_events"][:3]
                formatted.append(
                    f"Cultural events: {', '.join([e.get('name', 'Event') for e in events])}"
                )

            if insight.get("local_customs"):
                formatted.append(
                    f"Important customs: {', '.join(insight['local_customs'][:3])}"
                )

            return (
                "\n".join(formatted)
                if formatted
                else "Cultural insights available but not formatted."
            )

        except Exception as e:
            return f"Error formatting culture context: {e}"

    def _format_gastronomy_context(self, gastronomy_data: dict) -> str:
        """Format gastronomy agent data for itinerary context."""
        if not gastronomy_data:
            return "No gastronomy recommendations available."

        try:
            recommendation = gastronomy_data.get("gastronomy_recommendation", {})
            formatted = []

            if recommendation.get("signature_dishes"):
                formatted.append(
                    f"Must-try dishes: {', '.join(recommendation['signature_dishes'][:3])}"
                )

            if recommendation.get("restaurant_recommendations"):
                restaurants = recommendation["restaurant_recommendations"][:3]
                names = [r.get("name", "Restaurant") for r in restaurants]
                formatted.append(f"Recommended restaurants: {', '.join(names)}")

            if recommendation.get("food_experiences"):
                experiences = recommendation["food_experiences"][:2]
                exp_names = [e.get("name", "Food Experience") for e in experiences]
                formatted.append(f"Food experiences: {', '.join(exp_names)}")

            return (
                "\n".join(formatted)
                if formatted
                else "Gastronomy data available but not formatted."
            )

        except Exception as e:
            return f"Error formatting gastronomy context: {e}"

    def _format_logistics_context(self, logistics_data: dict) -> str:
        """Format logistics agent data for itinerary context."""
        if not logistics_data:
            return "No logistics information available."

        try:
            info = logistics_data.get("logistics_info", {})
            formatted = []

            if info.get("local_transport"):
                transport = info["local_transport"]
                formatted.append(
                    f"Local transport: {transport.get('best_option', 'Multiple options available')}"
                )

            if info.get("accommodation"):
                accommodations = info["accommodation"]
                if accommodations:
                    acc_info = accommodations[0]
                    formatted.append(
                        f"Accommodation area: {acc_info.get('location', 'Central location')}"
                    )

            return (
                "\n".join(formatted)
                if formatted
                else "Logistics data available but not formatted."
            )

        except Exception as e:
            return f"Error formatting logistics context: {e}"

    def get_capabilities(self) -> AgentCapabilities:
        """Return agent capabilities."""
        return self.capabilities

    def health_check(self) -> dict[str, Any]:
        """Perform health check on agent."""
        try:
            return {
                "agent_type": self.agent_type.value,
                "status": "healthy",
                "provider": self.provider,
                "capabilities": self.capabilities.model_dump(),
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            return {
                "agent_type": self.agent_type.value,
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }
