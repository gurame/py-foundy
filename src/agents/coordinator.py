"""Multi-Agent Travel Planning Coordinator.

Implements AI Rule 20 multi-agent orchestration with:
- Planner-Executor-Critic pattern
- Structured messaging via Pydantic models
- Coordinating agent for routing and dependency management
- Bounded lifetimes and resource limits
- Observable communication channels
- Deterministic agent scheduling and coordination
"""

from __future__ import annotations

import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from typing import Any

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from agents.culture_agent import CultureAgent
from agents.gastronomy_agent import GastronomyAgent
from agents.itinerary_agent import ItineraryAgent
from agents.logistics_agent import LogisticsAgent
from agents.schemas import (
    AgentMessage,
    AgentType,
    CoordinatorState,
    MessageType,
    TravelQuery,
)
from agents.story_agent import StoryAgent
from core.providers import llm_factory


class TravelCoordinator:
    """Coordinates multiple specialized travel agents to create comprehensive travel plans."""

    def __init__(self, provider: str | None = None, max_timeout: int = 300):
        """Initialize the travel coordinator.

        Args:
            provider: LLM provider to use
            max_timeout: Maximum time in seconds for entire coordination process
        """
        self.agent_type = AgentType.COORDINATOR
        self.provider = provider
        self.max_timeout = max_timeout
        self.max_concurrent_agents = 3  # Limit concurrent agent execution

        # Initialize specialized agents
        self.agents: dict[AgentType, Any] = {
            AgentType.CULTURE: CultureAgent(provider),
            AgentType.GASTRONOMY: GastronomyAgent(provider),
            AgentType.LOGISTICS: LogisticsAgent(provider),
            AgentType.ITINERARY: ItineraryAgent(provider),
            AgentType.STORY: StoryAgent(provider),
        }

        # Agent execution order and dependencies
        self.execution_phases = {
            "information_gathering": [
                AgentType.CULTURE,
                AgentType.GASTRONOMY,
                AgentType.LOGISTICS,
            ],  # Parallel - independent information gathering
            "synthesis": [
                AgentType.ITINERARY,
            ],  # Sequential - depends on information gathering
            "storytelling": [
                AgentType.STORY,
            ],  # Final - depends on culture and itinerary
        }

        # Coordinator system prompt for final synthesis
        self.synthesis_prompt = """You are a travel planning coordinator synthesizing inputs from specialized agents.

You have received the following expert recommendations:
{agent_responses}

User's original request:
Destination: {destination}
Dates: {start_date} to {end_date}
Travelers: {travelers}
Budget: {budget_range}
Style: {travel_style}
Dietary restrictions: {dietary_restrictions}
Special requests: {special_requests}

Synthesize this information into a coherent executive summary that:
1. Highlights key cultural insights and must-see experiences
2. Summarizes culinary recommendations and dining strategy
3. Identifies any conflicts or gaps in recommendations
4. Provides practical next steps for the traveler

Be concise but comprehensive. Focus on actionable recommendations."""

    def coordinate_travel_planning(
        self, travel_query: TravelQuery, session_id: str
    ) -> dict[str, Any]:
        """Coordinate multiple agents to create comprehensive travel plan."""
        correlation_id = str(uuid.uuid4())

        # Initialize coordinator state
        state = CoordinatorState(
            session_id=session_id,
            travel_query=travel_query,
            deadline=datetime.utcnow() + timedelta(seconds=self.max_timeout),
            agent_responses={},
            completed_agents=set(),
            failed_agents=set(),
        )

        try:
            # Execute agents in phases
            for phase_name, agent_types in self.execution_phases.items():
                if not agent_types:  # Skip empty phases
                    continue

                print(f"Starting phase: {phase_name} with agents: {agent_types}")
                state.current_phase = phase_name

                # Check timeout
                if datetime.utcnow() > state.deadline:
                    raise TimeoutError(f"Coordination timeout in phase {phase_name}")

                # Execute agents in current phase
                phase_results = self._execute_agent_phase(
                    agent_types, travel_query, correlation_id, state.deadline, state
                )

                # Update state with results
                for agent_type, result in phase_results.items():
                    if result.message_type == MessageType.RESPONSE:
                        state.completed_agents.add(agent_type)
                        state.agent_responses[agent_type] = result.payload
                    else:
                        state.failed_agents.add(agent_type)
                        print(
                            f"Agent {agent_type} failed: {result.payload.get('error')}"
                        )

            # Synthesize final response
            final_output = self._synthesize_responses(state)

            return {
                "session_id": session_id,
                "correlation_id": correlation_id,
                "status": "completed",
                "completed_agents": list(state.completed_agents),
                "failed_agents": list(state.failed_agents),
                "execution_time": (
                    datetime.utcnow() - state.start_time
                ).total_seconds(),
                "final_recommendations": final_output,
                "individual_agent_responses": {
                    agent_type.value: response
                    for agent_type, response in state.agent_responses.items()
                },
            }

        except Exception as e:
            return {
                "session_id": session_id,
                "correlation_id": correlation_id,
                "status": "failed",
                "error": str(e),
                "error_type": type(e).__name__,
                "completed_agents": list(state.completed_agents),
                "failed_agents": list(state.failed_agents),
                "execution_time": (
                    datetime.utcnow() - state.start_time
                ).total_seconds(),
                "partial_responses": {
                    agent_type.value: response
                    for agent_type, response in state.agent_responses.items()
                },
            }

    def _execute_agent_phase(
        self,
        agent_types: list[AgentType],
        travel_query: TravelQuery,
        correlation_id: str,
        deadline: datetime,
        state: CoordinatorState | None = None,
    ) -> dict[AgentType, AgentMessage]:
        """Execute a phase of agents with timeout and concurrency control."""
        results = {}

        # Use ThreadPoolExecutor for concurrent agent execution
        with ThreadPoolExecutor(max_workers=self.max_concurrent_agents) as executor:
            # Submit agent tasks
            future_to_agent = {
                executor.submit(
                    self._execute_single_agent,
                    agent_type,
                    travel_query,
                    correlation_id,
                    state,
                ): agent_type
                for agent_type in agent_types
                if agent_type in self.agents
            }

            # Collect results with timeout
            for future in as_completed(future_to_agent, timeout=30):
                agent_type = future_to_agent[future]
                try:
                    result = future.result()
                    results[agent_type] = result
                except Exception as e:
                    # Create error message for failed agent
                    results[agent_type] = AgentMessage(
                        message_id=str(uuid.uuid4()),
                        sender=agent_type,
                        recipient=AgentType.COORDINATOR,
                        message_type=MessageType.ERROR,
                        correlation_id=correlation_id,
                        payload={"error": str(e), "error_type": type(e).__name__},
                    )

                # Check global timeout
                if datetime.utcnow() > deadline:
                    break

        return results

    def _execute_single_agent(
        self,
        agent_type: AgentType,
        travel_query: TravelQuery,
        correlation_id: str,
        state: CoordinatorState | None = None,
    ) -> AgentMessage:
        """Execute a single agent with error handling and dependency data."""
        agent = self.agents.get(agent_type)
        if not agent:
            raise ValueError(f"Agent {agent_type} not available")

        # Pass dependency data to agents that need it
        if agent_type == AgentType.ITINERARY:
            return agent.process_request(
                travel_query,
                correlation_id,
                culture_data=state.agent_responses.get(AgentType.CULTURE)
                if state
                else None,
                gastronomy_data=state.agent_responses.get(AgentType.GASTRONOMY)
                if state
                else None,
                logistics_data=state.agent_responses.get(AgentType.LOGISTICS)
                if state
                else None,
            )
        elif agent_type == AgentType.STORY:
            return agent.process_request(
                travel_query,
                correlation_id,
                culture_data=state.agent_responses.get(AgentType.CULTURE)
                if state
                else None,
                itinerary_data=state.agent_responses.get(AgentType.ITINERARY)
                if state
                else None,
            )
        else:
            return agent.process_request(travel_query, correlation_id)

    def _synthesize_responses(self, state: CoordinatorState) -> str:
        """Synthesize agent responses into final recommendations."""
        try:
            # Format agent responses for synthesis
            agent_summaries = []
            for agent_type, response in state.agent_responses.items():
                summary = f"\n{agent_type.value.upper()} AGENT:\n"
                if "culture_insight" in response:
                    culture = response["culture_insight"]
                    summary += f"- Cultural highlights: {', '.join(culture.get('cultural_highlights', [])[:3])}\n"
                    summary += f"- Local customs: {', '.join(culture.get('local_customs', [])[:2])}\n"
                elif "gastronomy_recommendation" in response:
                    gastro = response["gastronomy_recommendation"]
                    summary += f"- Signature dishes: {', '.join(gastro.get('signature_dishes', [])[:3])}\n"
                    summary += f"- Top restaurants: {len(gastro.get('restaurant_recommendations', []))} recommendations\n"
                elif "logistics_info" in response:
                    logistics = response["logistics_info"]
                    summary += f"- Transportation: {logistics.get('local_transport', {}).get('best_option', 'Available')}\n"
                    summary += f"- Accommodation options: {len(logistics.get('accommodation', []))} found\n"
                elif "travel_itinerary" in response:
                    itinerary = response["travel_itinerary"]
                    summary += f"- Daily plans: {len(itinerary.get('daily_plans', []))} days planned\n"
                    summary += f"- Special experiences: {len(itinerary.get('special_experiences', []))} included\n"
                elif "travel_story" in response:
                    story = response["travel_story"]
                    summary += f"- Narrative themes: {', '.join(story.get('narrative_themes', [])[:2])}\n"
                    summary += f"- Memory suggestions: {len(story.get('memory_making_suggestions', []))} provided\n"
                else:
                    # Fallback for unknown response format
                    summary += f"- Response keys: {', '.join(response.keys())}\n"
                agent_summaries.append(summary)

            agent_responses_text = "\n".join(agent_summaries)

            # Create synthesis prompt
            llm_input = {
                "agent_responses": agent_responses_text,
                "destination": state.travel_query.destination,
                "start_date": state.travel_query.start_date.isoformat(),
                "end_date": state.travel_query.end_date.isoformat(),
                "travelers": state.travel_query.travelers,
                "budget_range": state.travel_query.budget_range.value,
                "travel_style": ", ".join(
                    [s.value for s in state.travel_query.travel_style]
                ),
                "dietary_restrictions": ", ".join(
                    state.travel_query.dietary_restrictions
                )
                or "None",
                "special_requests": state.travel_query.special_requests or "None",
            }

            # Use LLM to synthesize final recommendations
            llm = llm_factory(self.provider)
            prompt_template = ChatPromptTemplate.from_template(self.synthesis_prompt)
            chain = prompt_template | llm | StrOutputParser()

            synthesis = chain.invoke(llm_input)
            return synthesis

        except Exception as e:
            return f"Error synthesizing responses: {e}\n\nRaw agent data: {state.agent_responses}"

    def get_agent_health(self) -> dict[str, Any]:
        """Get health status of all managed agents."""
        health_status = {
            "coordinator": {
                "status": "healthy",
                "agents_managed": len(self.agents),
                "max_timeout": self.max_timeout,
                "timestamp": datetime.utcnow().isoformat(),
            },
            "agents": {},
        }

        for agent_type, agent in self.agents.items():
            try:
                health_status["agents"][agent_type.value] = agent.health_check()
            except Exception as e:
                health_status["agents"][agent_type.value] = {
                    "status": "unhealthy",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                }

        return health_status

    def get_capabilities(self) -> dict[str, Any]:
        """Get capabilities of coordinator and all agents."""
        capabilities = {
            "coordinator": {
                "max_timeout": self.max_timeout,
                "max_concurrent_agents": self.max_concurrent_agents,
                "execution_phases": self.execution_phases,
            },
            "agents": {},
        }

        for agent_type, agent in self.agents.items():
            try:
                capabilities["agents"][
                    agent_type.value
                ] = agent.get_capabilities().model_dump()
            except Exception as e:
                capabilities["agents"][agent_type.value] = {"error": str(e)}

        return capabilities
