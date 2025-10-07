"""Story Weaver Agent.

Specializes in:
- Travel narrative creation and storytelling
- Memory capture and documentation suggestions
- Photo moment recommendations
- Cultural story context and historical connections
- Personal journey narrative weaving
- Experience summarization and reflection prompts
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
    TravelQuery,
    TravelStory,
)
from core.providers import llm_factory
from rag.retriever import retrieve
from tools.story_tools import (
    create_memory_prompts,
    generate_cultural_stories,
    get_photo_opportunities,
)


class StoryAgent:
    """Expert agent for creating compelling travel narratives and memory guides."""

    def __init__(self, provider: str | None = None):
        """Initialize the story agent."""
        self.agent_type = AgentType.STORY
        self.provider = provider
        self.capabilities = AgentCapabilities(
            agent_type=self.agent_type,
            supported_inputs=[
                "destination",
                "travel_dates",
                "cultural_context",
                "itinerary",
                "personal_preferences",
            ],
            output_format="TravelStory",
            max_processing_time=45,
            resource_limits={
                "max_tokens": 3500,
                "max_rag_docs": 5,
                "max_tool_calls": 8,
            },
            dependencies=[AgentType.CULTURE, AgentType.ITINERARY],
        )

        # Story-specific system prompt
        self.system_prompt = """You are an expert travel storyteller and narrative creator.
Your expertise covers:
- Weaving compelling travel narratives that connect destinations with personal experiences
- Creating memory capture guides and meaningful photo opportunity suggestions
- Providing historical and cultural context to enrich the travel story
- Developing reflection prompts and journaling suggestions
- Crafting pre-trip anticipation narratives and post-trip memory summaries
- Connecting individual experiences to broader cultural and historical themes
- Creating shareable travel stories for social media and personal documentation
- Suggesting meaningful souvenirs and memory-making activities

Create engaging, personal narratives that transform a simple trip into a meaningful journey of discovery.
Focus on storytelling elements: setting, characters (locals, fellow travelers), conflict (challenges overcome),
resolution (personal growth, insights gained), and theme (what this journey means).

Include specific suggestions for:
- Photo opportunities that tell the story
- Conversations to have with locals
- Moments to pause and reflect
- Journaling prompts for daily reflection
- Ways to document and share the experience

Make every trip feel like a story worth telling.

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
                    "Budget Range: {budget_range}\n\n"
                    "Cultural Context:\n{culture_context}\n\n"
                    "Itinerary Context:\n{itinerary_context}\n\n"
                    "Additional Story Context:\n{story_context}\n\n"
                    "Please create a compelling travel story narrative with memory-making suggestions.",
                ),
            ]
        )

    def process_request(
        self,
        travel_query: TravelQuery,
        correlation_id: str,
        culture_data: dict[Any, Any] | None = None,
        itinerary_data: dict[Any, Any] | None = None,
    ) -> AgentMessage:
        """Process travel query to create travel story narrative."""
        try:
            # Get story-specific context
            story_context = self._get_story_context(travel_query)

            # Format agent data for context
            culture_context = self._format_culture_context(culture_data or {})
            itinerary_context = self._format_itinerary_context(itinerary_data or {})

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
                "itinerary_context": itinerary_context,
                "story_context": story_context,
            }

            # Create LLM chain
            llm = llm_factory(self.provider)
            output_parser = PydanticOutputParser(pydantic_object=TravelStory)

            prompt_with_format = self.prompt_template.partial(
                format_instructions=output_parser.get_format_instructions()
            )

            chain = prompt_with_format | llm | output_parser

            # Generate story narrative
            story = chain.invoke(llm_input)

            # Create response message
            return AgentMessage(
                message_id=str(uuid.uuid4()),
                sender=self.agent_type,
                recipient=AgentType.COORDINATOR,
                message_type=MessageType.RESPONSE,
                correlation_id=correlation_id,
                payload={"travel_story": story.model_dump()},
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

    def _get_story_context(self, travel_query: TravelQuery) -> str:
        """Get story-specific context and suggestions."""
        try:
            context_parts = []

            # Get photo opportunities
            try:
                photo_ops = get_photo_opportunities.invoke(
                    {
                        "destination": travel_query.destination,
                        "travel_style": [
                            style.value for style in travel_query.travel_style
                        ],
                        "season": travel_query.start_date.strftime("%B"),
                    }
                )
                context_parts.append(f"PHOTO OPPORTUNITIES:\n{photo_ops}")
            except Exception as e:
                context_parts.append(f"Photo opportunities unavailable: {e}")

            # Get memory-making prompts
            try:
                memory_prompts = create_memory_prompts.invoke(
                    {
                        "destination": travel_query.destination,
                        "duration": (
                            travel_query.end_date - travel_query.start_date
                        ).days,
                        "travelers": travel_query.travelers,
                    }
                )
                context_parts.append(f"MEMORY PROMPTS:\n{memory_prompts}")
            except Exception as e:
                context_parts.append(f"Memory prompts unavailable: {e}")

            # Get cultural stories
            try:
                cultural_stories = generate_cultural_stories.invoke(
                    {
                        "destination": travel_query.destination,
                        "interests": [
                            style.value for style in travel_query.travel_style
                        ],
                    }
                )
                context_parts.append(f"CULTURAL STORIES:\n{cultural_stories}")
            except Exception as e:
                context_parts.append(f"Cultural stories unavailable: {e}")

            # RAG search for travel stories and inspiration
            try:
                story_keywords = [
                    f"{travel_query.destination} travel stories",
                    f"{travel_query.destination} personal experiences",
                    f"meaningful travel {travel_query.destination}",
                ]

                rag_docs = []
                for keyword in story_keywords[:2]:
                    docs = retrieve(keyword, k=1)
                    rag_docs.extend(docs)

                if rag_docs:
                    rag_context = "\n\n".join(
                        [
                            f"Travel Story: {doc.page_content[:250]}..."
                            for doc in rag_docs[:2]
                        ]
                    )
                    context_parts.append(f"INSPIRATION STORIES:\n{rag_context}")

            except Exception as e:
                context_parts.append(f"Travel story search note: {e}")

            return (
                "\n\n".join(context_parts)
                if context_parts
                else "Limited story context available."
            )

        except Exception as e:
            return f"Error retrieving story context: {e}"

    def _format_culture_context(self, culture_data: dict) -> str:
        """Format culture agent data for story context."""
        if not culture_data:
            return "No cultural context available for story integration."

        try:
            insight = culture_data.get("culture_insight", {})
            formatted = []

            if insight.get("historical_context"):
                formatted.append(
                    f"Historical backdrop: {insight['historical_context']}"
                )

            if insight.get("cultural_highlights"):
                highlights = insight["cultural_highlights"][:3]
                formatted.append(f"Cultural story elements: {', '.join(highlights)}")

            if insight.get("local_traditions"):
                traditions = insight["local_traditions"][:2]
                formatted.append(f"Traditional experiences: {', '.join(traditions)}")

            if insight.get("cultural_events"):
                events = insight["cultural_events"][:2]
                event_names = [e.get("name", "Cultural Event") for e in events]
                formatted.append(
                    f"Possible cultural encounters: {', '.join(event_names)}"
                )

            return (
                "\n".join(formatted)
                if formatted
                else "Cultural context available but needs formatting."
            )

        except Exception as e:
            return f"Error formatting culture context: {e}"

    def _format_itinerary_context(self, itinerary_data: dict) -> str:
        """Format itinerary agent data for story context."""
        if not itinerary_data:
            return "No itinerary context available for story structure."

        try:
            itinerary = itinerary_data.get("travel_itinerary", {})
            formatted = []

            if itinerary.get("daily_plans"):
                daily_plans = itinerary["daily_plans"]
                if daily_plans:
                    first_day = daily_plans[0]
                    activities = first_day.get("activities", [])[:3]
                    if activities:
                        activity_names = [
                            act.get("name", "Activity") for act in activities
                        ]
                        formatted.append(
                            f"Story arc activities: {', '.join(activity_names)}"
                        )

            if itinerary.get("narrative_themes"):
                themes = itinerary["narrative_themes"][:2]
                formatted.append(f"Journey themes: {', '.join(themes)}")

            if itinerary.get("special_experiences"):
                experiences = itinerary["special_experiences"][:2]
                exp_names = [exp.get("name", "Experience") for exp in experiences]
                formatted.append(f"Memorable moments: {', '.join(exp_names)}")

            return (
                "\n".join(formatted)
                if formatted
                else "Itinerary data available but needs story integration."
            )

        except Exception as e:
            return f"Error formatting itinerary context: {e}"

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
