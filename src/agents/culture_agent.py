"""Culture & Destinations Expert Agent.

Specializes in:
- Cultural insights and historical context
- Local customs and etiquette
- Cultural events and festivals
- Language basics and communication tips
- Respectful travel guidelines
- Best visiting times and seasonal considerations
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
    CultureInsight,
    MessageType,
    TravelQuery,
)
from core.providers import llm_factory
from rag.retriever import retrieve


class CultureAgent:
    """Expert agent for cultural insights and destination information."""

    def __init__(self, provider: str | None = None):
        """Initialize the culture agent."""
        self.agent_type = AgentType.CULTURE
        self.provider = provider
        self.capabilities = AgentCapabilities(
            agent_type=self.agent_type,
            supported_inputs=["destination", "travel_dates", "travel_style"],
            output_format="CultureInsight",
            max_processing_time=30,
            resource_limits={"max_tokens": 2000, "max_rag_docs": 5},
            dependencies=[],
        )

        # Culture-specific system prompt
        self.system_prompt = """You are a world-renowned cultural expert and travel anthropologist.
Your expertise covers:
- Deep cultural insights and historical context
- Local customs, traditions, and social etiquette
- Cultural events, festivals, and seasonal celebrations
- Language basics and respectful communication
- Sacred sites and cultural sensitivity guidelines
- Regional variations and local communities

Provide comprehensive, respectful cultural guidance that enhances travelers'
understanding and appreciation of destinations. Always emphasize cultural respect
and responsible tourism practices.

Format your response as a structured CultureInsight with specific, actionable advice.
Base recommendations on the destination, travel dates, and traveler preferences.
If you find relevant cultural information in the provided context, cite it appropriately.

{format_instructions}"""

        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", self.system_prompt),
                (
                    "human",
                    "Destination: {destination}\n"
                    "Travel Dates: {start_date} to {end_date}\n"
                    "Travelers: {travelers} people\n"
                    "Travel Style: {travel_style}\n"
                    "Special Requests: {special_requests}\n\n"
                    "Context from knowledge base:\n{context}\n\n"
                    "Please provide detailed cultural insights for this trip.",
                ),
            ]
        )

    def process_request(
        self, travel_query: TravelQuery, correlation_id: str
    ) -> AgentMessage:
        """Process a travel query and return cultural insights."""
        try:
            # Retrieve relevant cultural information
            context = self._get_cultural_context(travel_query.destination)

            # Prepare LLM input
            llm_input = {
                "destination": travel_query.destination,
                "start_date": travel_query.start_date.isoformat(),
                "end_date": travel_query.end_date.isoformat(),
                "travelers": travel_query.travelers,
                "travel_style": ", ".join(
                    [style.value for style in travel_query.travel_style]
                ),
                "special_requests": travel_query.special_requests,
                "context": context,
            }

            # Create LLM chain
            llm = llm_factory(self.provider)
            output_parser = PydanticOutputParser(pydantic_object=CultureInsight)

            # Add format instructions to prompt
            prompt_with_format = self.prompt_template.partial(
                format_instructions=output_parser.get_format_instructions()
            )

            chain = prompt_with_format | llm | output_parser

            # Generate cultural insights
            culture_insight = chain.invoke(llm_input)

            # Create response message
            return AgentMessage(
                message_id=str(uuid.uuid4()),
                sender=self.agent_type,
                recipient=AgentType.COORDINATOR,
                message_type=MessageType.RESPONSE,
                correlation_id=correlation_id,
                payload={"culture_insight": culture_insight.model_dump()},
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

    def _get_cultural_context(self, destination: str) -> str:
        """Retrieve relevant cultural information from knowledge base."""
        try:
            # Search for cultural information about the destination
            culture_keywords = [
                f"{destination} culture",
                f"{destination} customs",
                f"{destination} traditions",
                f"{destination} festivals",
                f"{destination} etiquette",
            ]

            context_docs = []
            for keyword in culture_keywords:
                docs = retrieve(keyword, k=2)
                context_docs.extend(docs)

            # Deduplicate and format context
            seen_content = set()
            unique_docs = []
            for doc in context_docs:
                content_preview = doc.page_content[:100]
                if content_preview not in seen_content:
                    seen_content.add(content_preview)
                    unique_docs.append(doc)

            # Limit to most relevant documents
            unique_docs = unique_docs[
                : self.capabilities.resource_limits["max_rag_docs"]
            ]

            if unique_docs:
                context = "\n\n".join(
                    [
                        f"Source: {doc.metadata.get('source', 'Knowledge Base')}\n{doc.page_content[:300]}..."
                        for doc in unique_docs
                    ]
                )
            else:
                context = "No specific cultural information found in knowledge base."

            return context

        except Exception as e:
            return f"Error retrieving cultural context: {e}"

    def get_capabilities(self) -> AgentCapabilities:
        """Return agent capabilities."""
        return self.capabilities

    def health_check(self) -> dict[str, Any]:
        """Perform health check on agent."""
        try:
            # Test basic functionality
            TravelQuery(
                destination="Paris",
                start_date=datetime.now().date(),
                end_date=(datetime.now() + timedelta(days=3)).date(),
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
