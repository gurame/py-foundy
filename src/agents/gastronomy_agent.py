"""Gastronomy Expert Agent.

Specializes in:
- Local cuisine and signature dishes
- Restaurant recommendations across budget ranges
- Street food and local food markets
- Dietary restrictions and accommodations
- Food experiences and cooking classes
- Wine/beverage pairings and local specialties
- Food safety and etiquette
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
    GastronomyRecommendation,
    MessageType,
    TravelQuery,
)
from core.providers import llm_factory
from rag.retriever import retrieve
from tools.travel_tools import get_destination_info, search_restaurants


class GastronomyAgent:
    """Expert agent for culinary experiences and food recommendations."""

    def __init__(self, provider: str | None = None):
        """Initialize the gastronomy agent."""
        self.agent_type = AgentType.GASTRONOMY
        self.provider = provider
        self.capabilities = AgentCapabilities(
            agent_type=self.agent_type,
            supported_inputs=[
                "destination",
                "dietary_restrictions",
                "budget_range",
                "travel_style",
            ],
            output_format="GastronomyRecommendation",
            max_processing_time=30,
            resource_limits={"max_tokens": 2500, "max_rag_docs": 6},
            dependencies=[],
        )

        # Gastronomy-specific system prompt
        self.system_prompt = """You are a world-class culinary expert and food travel specialist.
Your expertise covers:
- Regional cuisines, signature dishes, and culinary traditions
- Restaurant recommendations from street food to fine dining
- Local food markets, food halls, and authentic food experiences
- Dietary restrictions and food allergies accommodation
- Cooking classes, food tours, and culinary workshops
- Wine, beer, and beverage pairings with local specialties
- Food safety, etiquette, and respectful dining practices
- Seasonal ingredients and food festivals

Provide comprehensive culinary guidance that enhances travelers' food experiences
while respecting local food culture and dietary needs. Always consider budget
constraints and provide options across price ranges.

Focus on authentic, local experiences over tourist traps. Include practical
information like operating hours, reservation requirements, and payment methods.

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
                    "Dietary Restrictions: {dietary_restrictions}\n"
                    "Travel Style: {travel_style}\n"
                    "Special Requests: {special_requests}\n\n"
                    "Context from knowledge base:\n{context}\n\n"
                    "Please provide comprehensive gastronomy recommendations for this trip.",
                ),
            ]
        )

    def process_request(
        self, travel_query: TravelQuery, correlation_id: str
    ) -> AgentMessage:
        """Process a travel query and return gastronomy recommendations."""
        try:
            # Retrieve relevant food and restaurant information
            context = self._get_food_context(
                travel_query.destination, travel_query.dietary_restrictions
            )

            # Prepare LLM input
            llm_input = {
                "destination": travel_query.destination,
                "start_date": travel_query.start_date.isoformat(),
                "end_date": travel_query.end_date.isoformat(),
                "travelers": travel_query.travelers,
                "budget_range": travel_query.budget_range.value,
                "dietary_restrictions": ", ".join(travel_query.dietary_restrictions)
                or "None",
                "travel_style": ", ".join(
                    [style.value for style in travel_query.travel_style]
                ),
                "special_requests": travel_query.special_requests,
                "context": context,
            }

            # Create LLM chain
            llm = llm_factory(self.provider)
            output_parser = PydanticOutputParser(
                pydantic_object=GastronomyRecommendation
            )

            # Add format instructions to prompt
            prompt_with_format = self.prompt_template.partial(
                format_instructions=output_parser.get_format_instructions()
            )

            chain = prompt_with_format | llm | output_parser

            # Generate gastronomy recommendations
            gastronomy_rec = chain.invoke(llm_input)

            # Create response message
            return AgentMessage(
                message_id=str(uuid.uuid4()),
                sender=self.agent_type,
                recipient=AgentType.COORDINATOR,
                message_type=MessageType.RESPONSE,
                correlation_id=correlation_id,
                payload={"gastronomy_recommendation": gastronomy_rec.model_dump()},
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

    def _get_food_context(
        self, destination: str, dietary_restrictions: list[str]
    ) -> str:
        """Retrieve comprehensive food information using tools and knowledge base."""
        try:
            context_parts = []

            # 1. Use destination info tool to get cultural food context
            try:
                dest_info = get_destination_info.invoke(
                    {"destination": destination, "query_type": "culture"}
                )
                context_parts.append(f"DESTINATION CULTURE INFO:\n{dest_info}")
            except Exception as e:
                context_parts.append(f"Could not retrieve destination culture: {e}")

            # 2. Use restaurant search tool with dietary restrictions
            try:
                dietary_str = (
                    ", ".join(dietary_restrictions) if dietary_restrictions else ""
                )
                restaurants = search_restaurants.invoke(
                    {
                        "destination": destination,
                        "cuisine_type": "local",
                        "dietary_restrictions": dietary_str,
                    }
                )
                context_parts.append(f"RESTAURANT RECOMMENDATIONS:\n{restaurants}")
            except Exception as e:
                context_parts.append(f"Could not retrieve restaurant info: {e}")

            # 3. Supplement with RAG knowledge base (traditional approach)
            try:
                food_keywords = [
                    f"{destination} cuisine",
                    f"{destination} signature dishes",
                    f"{destination} food culture",
                ]

                # Add dietary-specific keywords
                for restriction in dietary_restrictions:
                    food_keywords.append(f"{destination} {restriction} food")

                rag_docs = []
                for keyword in food_keywords[:3]:  # Limit to avoid too many calls
                    docs = retrieve(keyword, k=1)
                    rag_docs.extend(docs)

                if rag_docs:
                    rag_context = "\n\n".join(
                        [
                            f"Knowledge Base: {doc.page_content[:200]}..."
                            for doc in rag_docs[:3]
                        ]
                    )
                    context_parts.append(f"KNOWLEDGE BASE CONTEXT:\n{rag_context}")

            except Exception as e:
                context_parts.append(f"RAG retrieval note: {e}")

            # Combine all context sources
            if context_parts:
                return "\n\n" + "\n\n".join(context_parts)
            else:
                return "No specific culinary information found."

        except Exception as e:
            return f"Error retrieving comprehensive food context: {e}"

    def get_capabilities(self) -> AgentCapabilities:
        """Return agent capabilities."""
        return self.capabilities

    def health_check(self) -> dict[str, Any]:
        """Perform health check on agent."""
        try:
            # Test basic functionality
            TravelQuery(
                destination="Tokyo",
                start_date=datetime.now().date(),
                end_date=(datetime.now() + timedelta(days=3)).date(),
                dietary_restrictions=["vegetarian"],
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
