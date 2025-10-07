"""Travel Logistics Planner Agent.

Specializes in:
- Transportation planning and booking
- Accommodation recommendations and availability
- Travel document requirements (visas, passports)
- Health and safety information
- Budget planning and cost estimation
- Local transportation and mobility options
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate

from agents.schemas import (
    AgentCapabilities,
    AgentMessage,
    AgentType,
    LogisticsInfo,
    MessageType,
    TravelQuery,
)
from core.providers import llm_factory
from rag.retriever import retrieve
from tools.logistics_tools import (
    check_visa_requirements,
    estimate_travel_costs,
    find_accommodations,
    get_local_transport_info,
    search_flights,
)
from tools.travel_tools import (
    check_weather_forecast,
    get_destination_info,
)


class LogisticsAgent:
    """Expert agent for travel logistics, transportation, and accommodation."""

    def __init__(self, provider: str | None = None):
        """Initialize the logistics agent."""
        self.agent_type = AgentType.LOGISTICS
        self.provider = provider
        self.capabilities = AgentCapabilities(
            agent_type=self.agent_type,
            supported_inputs=[
                "destination",
                "travel_dates",
                "travelers",
                "budget_range",
            ],
            output_format="LogisticsInfo",
            max_processing_time=45,
            resource_limits={
                "max_tokens": 3000,
                "max_rag_docs": 5,
                "max_tool_calls": 8,
            },
            dependencies=[
                AgentType.CULTURE
            ],  # May need cultural context for local transport
        )

        # Logistics-specific system prompt
        self.system_prompt = """You are an expert travel logistics coordinator and planning specialist.
Your expertise covers:
- Flight bookings, airline recommendations, and routing optimization
- Hotel, hostel, and alternative accommodation options across all budget ranges
- Visa requirements, passport validity, and travel documentation
- Local transportation systems (metro, bus, taxi, ride-sharing, car rentals)
- Travel insurance recommendations and health/safety requirements
- Budget planning, cost estimation, and money-saving strategies
- Booking platforms, timing strategies, and cancellation policies
- Border crossing requirements and international travel logistics

Provide comprehensive, practical logistics guidance that ensures smooth, well-organized travel.
Always consider budget constraints, traveler safety, and local regulations.

Focus on actionable recommendations with specific booking platforms, estimated costs,
and step-by-step guidance. Include backup plans and alternatives.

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
                    "Travel Style: {travel_style}\n"
                    "Special Requests: {special_requests}\n\n"
                    "Context from tools and knowledge base:\n{context}\n\n"
                    "Please provide comprehensive logistics planning for this trip.",
                ),
            ]
        )

    def process_request(
        self, travel_query: TravelQuery, correlation_id: str
    ) -> AgentMessage:
        """Process a travel query and return logistics recommendations."""
        try:
            # Retrieve comprehensive logistics information
            context = self._get_logistics_context(travel_query)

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
                "special_requests": travel_query.special_requests,
                "context": context,
            }

            # Create LLM chain
            llm = llm_factory(self.provider)
            output_parser = PydanticOutputParser(pydantic_object=LogisticsInfo)

            # Add format instructions to prompt
            prompt_with_format = self.prompt_template.partial(
                format_instructions=output_parser.get_format_instructions()
            )

            chain = prompt_with_format | llm | output_parser

            # Generate logistics recommendations
            logistics_info = chain.invoke(llm_input)

            # Create response message
            return AgentMessage(
                message_id=str(uuid.uuid4()),
                sender=self.agent_type,
                recipient=AgentType.COORDINATOR,
                message_type=MessageType.RESPONSE,
                correlation_id=correlation_id,
                payload={"logistics_info": logistics_info.model_dump()},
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

    def _get_logistics_context(self, travel_query: TravelQuery) -> str:
        """Retrieve comprehensive logistics information using tools and knowledge base."""
        try:
            context_parts = []

            # 1. Get destination overview for logistics planning
            try:
                dest_info = get_destination_info.invoke(
                    {"destination": travel_query.destination, "query_type": "overview"}
                )
                context_parts.append(f"DESTINATION OVERVIEW:\n{dest_info}")
            except Exception as e:
                context_parts.append(f"Destination overview unavailable: {e}")

            # 2. Check weather for packing and seasonal considerations
            try:
                weather = check_weather_forecast.invoke(
                    {
                        "destination": travel_query.destination,
                        "travel_dates": f"{travel_query.start_date} to {travel_query.end_date}",
                    }
                )
                context_parts.append(f"WEATHER FORECAST:\n{weather}")
            except Exception as e:
                context_parts.append(f"Weather forecast unavailable: {e}")

            # 3. Search for flights
            try:
                flights = search_flights.invoke(
                    {
                        "destination": travel_query.destination,
                        "departure_date": travel_query.start_date.isoformat(),
                        "return_date": travel_query.end_date.isoformat(),
                        "travelers": travel_query.travelers,
                        "budget_range": travel_query.budget_range.value,
                    }
                )
                context_parts.append(f"FLIGHT OPTIONS:\n{flights}")
            except Exception as e:
                context_parts.append(f"Flight search unavailable: {e}")

            # 4. Find accommodations
            try:
                accommodations = find_accommodations.invoke(
                    {
                        "destination": travel_query.destination,
                        "checkin_date": travel_query.start_date.isoformat(),
                        "checkout_date": travel_query.end_date.isoformat(),
                        "travelers": travel_query.travelers,
                        "budget_range": travel_query.budget_range.value,
                    }
                )
                context_parts.append(f"ACCOMMODATION OPTIONS:\n{accommodations}")
            except Exception as e:
                context_parts.append(f"Accommodation search unavailable: {e}")

            # 5. Check visa requirements
            try:
                visa_info = check_visa_requirements.invoke(
                    {
                        "destination": travel_query.destination,
                        "nationality": "US",  # Default - could be made configurable
                        "trip_duration": (
                            travel_query.end_date - travel_query.start_date
                        ).days,
                    }
                )
                context_parts.append(f"VISA REQUIREMENTS:\n{visa_info}")
            except Exception as e:
                context_parts.append(f"Visa information unavailable: {e}")

            # 6. Get local transportation info
            try:
                local_transport = get_local_transport_info.invoke(
                    {"destination": travel_query.destination}
                )
                context_parts.append(f"LOCAL TRANSPORTATION:\n{local_transport}")
            except Exception as e:
                context_parts.append(f"Local transport info unavailable: {e}")

            # 7. Estimate travel costs
            try:
                cost_estimate = estimate_travel_costs.invoke(
                    {
                        "destination": travel_query.destination,
                        "duration_days": (
                            travel_query.end_date - travel_query.start_date
                        ).days,
                        "travelers": travel_query.travelers,
                        "budget_range": travel_query.budget_range.value,
                        "travel_style": [
                            style.value for style in travel_query.travel_style
                        ],
                    }
                )
                context_parts.append(f"COST ESTIMATES:\n{cost_estimate}")
            except Exception as e:
                context_parts.append(f"Cost estimation unavailable: {e}")

            # 8. Supplement with RAG knowledge base
            try:
                logistics_keywords = [
                    f"{travel_query.destination} transportation",
                    f"{travel_query.destination} hotels",
                    f"{travel_query.destination} travel guide",
                ]

                rag_docs = []
                for keyword in logistics_keywords[:2]:  # Limit RAG calls
                    docs = retrieve(keyword, k=1)
                    rag_docs.extend(docs)

                if rag_docs:
                    rag_context = "\n\n".join(
                        [
                            f"Knowledge Base: {doc.page_content[:250]}..."
                            for doc in rag_docs[:3]
                        ]
                    )
                    context_parts.append(f"ADDITIONAL CONTEXT:\n{rag_context}")

            except Exception as e:
                context_parts.append(f"Knowledge base search note: {e}")

            # Combine all context sources
            if context_parts:
                return "\n\n" + "\n\n".join(context_parts)
            else:
                return "Limited logistics information available."

        except Exception as e:
            return f"Error retrieving logistics context: {e}"

    def get_capabilities(self) -> AgentCapabilities:
        """Return agent capabilities."""
        return self.capabilities

    def health_check(self) -> dict[str, Any]:
        """Perform health check on agent."""
        try:
            # Test basic functionality
            TravelQuery(
                destination="London",
                start_date=datetime.now().date(),
                end_date=(datetime.now() + timedelta(days=5)).date(),
                travelers=2,
            )

            # This would normally process, but we'll just validate structure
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
