"""Tests for multi-agent travel planning system."""

from datetime import date, timedelta
from unittest.mock import Mock, patch

from src.agents.coordinator import TravelCoordinator
from src.agents.culture_agent import CultureAgent
from src.agents.gastronomy_agent import GastronomyAgent
from src.agents.schemas import (
    AgentType,
    CultureInsight,
    TravelBudgetRange,
    TravelQuery,
    TravelStyle,
)
from src.services.travel_service import TravelPlanningService


class TestTravelQuery:
    """Test travel query validation and structure."""

    def test_valid_travel_query(self) -> None:
        """Test creating a valid travel query."""
        query = TravelQuery(
            destination="Tokyo",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=5),
            travelers=2,
            budget_range=TravelBudgetRange.MODERATE,
            travel_style=[TravelStyle.CULTURAL, TravelStyle.FOOD_FOCUSED],
            dietary_restrictions=["vegetarian"],
            special_requests="Looking for authentic experiences",
        )

        assert query.destination == "Tokyo"
        assert query.travelers == 2
        assert len(query.travel_style) == 2
        assert "vegetarian" in query.dietary_restrictions

    def test_travel_query_defaults(self) -> None:
        """Test travel query with minimal required fields."""
        query = TravelQuery(
            destination="Paris",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=3),
        )

        assert query.travelers == 1  # Default
        assert query.budget_range == TravelBudgetRange.MODERATE  # Default
        assert query.travel_style == []  # Default empty list
        assert query.dietary_restrictions == []  # Default empty list


class TestCultureAgent:
    """Test culture agent functionality."""

    def test_culture_agent_initialization(self) -> None:
        """Test culture agent initializes correctly."""
        agent = CultureAgent()

        assert agent.agent_type == AgentType.CULTURE
        assert agent.capabilities.supported_inputs == [
            "destination",
            "travel_dates",
            "travel_style",
        ]
        assert agent.capabilities.output_format == "CultureInsight"
        assert agent.capabilities.max_processing_time == 30

    def test_culture_agent_health_check(self) -> None:
        """Test culture agent health check."""
        agent = CultureAgent()
        health = agent.health_check()

        assert health["agent_type"] == "culture"
        assert "status" in health
        assert "timestamp" in health

    @patch("src.agents.culture_agent.llm_factory")
    @patch("src.agents.culture_agent.retrieve")
    def test_culture_agent_process_request(
        self, mock_retrieve, mock_llm_factory
    ) -> None:
        """Test culture agent processes requests correctly."""
        # Mock dependencies
        mock_retrieve.return_value = [
            Mock(page_content="Tokyo culture info", metadata={"source": "guide"})
        ]

        mock_llm = Mock()
        mock_llm_factory.return_value = mock_llm

        # Mock the chain result
        mock_culture_insight = CultureInsight(
            location="Tokyo",
            cultural_highlights=["Senso-ji Temple", "Meiji Shrine"],
            local_customs=["Remove shoes", "Bow greeting"],
            best_visit_times=["Spring", "Fall"],
            cultural_events=[{"name": "Cherry Blossom Festival", "season": "Spring"}],
            language_tips=["Arigatou gozaimasu", "Sumimasen"],
            respect_guidelines=["Be quiet on trains", "Don't tip"],
        )

        # Create a mock chain that returns our culture insight
        mock_chain = Mock()
        mock_chain.invoke.return_value = mock_culture_insight
        mock_llm.__or__ = Mock(return_value=mock_chain)

        agent = CultureAgent()

        query = TravelQuery(
            destination="Tokyo",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=5),
        )

        result = agent.process_request(query, "test-correlation-id")

        assert result.sender == AgentType.CULTURE
        assert result.recipient == AgentType.COORDINATOR
        assert result.correlation_id == "test-correlation-id"
        assert "culture_insight" in result.payload


class TestGastronomyAgent:
    """Test gastronomy agent functionality."""

    def test_gastronomy_agent_initialization(self) -> None:
        """Test gastronomy agent initializes correctly."""
        agent = GastronomyAgent()

        assert agent.agent_type == AgentType.GASTRONOMY
        assert "dietary_restrictions" in agent.capabilities.supported_inputs
        assert agent.capabilities.output_format == "GastronomyRecommendation"
        assert agent.capabilities.resource_limits["max_rag_docs"] == 6

    def test_gastronomy_agent_dietary_restrictions_context(self) -> None:
        """Test gastronomy agent handles dietary restrictions in context search."""
        agent = GastronomyAgent()

        with patch("src.agents.gastronomy_agent.retrieve") as mock_retrieve:
            mock_retrieve.return_value = []

            agent._get_food_context("Tokyo", ["vegetarian", "gluten-free"])

            # Should have been called with dietary restriction searches
            call_args = [call[0][0] for call in mock_retrieve.call_args_list]
            assert any("vegetarian" in arg for arg in call_args)
            assert any("gluten-free" in arg for arg in call_args)


class TestTravelCoordinator:
    """Test travel coordinator functionality."""

    def test_coordinator_initialization(self) -> None:
        """Test coordinator initializes with agents."""
        coordinator = TravelCoordinator()

        assert coordinator.agent_type == AgentType.COORDINATOR
        assert AgentType.CULTURE in coordinator.agents
        assert AgentType.GASTRONOMY in coordinator.agents
        assert coordinator.max_timeout == 300  # Default 5 minutes

    def test_coordinator_health_check(self) -> None:
        """Test coordinator health check includes all agents."""
        coordinator = TravelCoordinator()
        health = coordinator.get_agent_health()

        assert "coordinator" in health
        assert "agents" in health
        assert "culture" in health["agents"]
        assert "gastronomy" in health["agents"]

    def test_coordinator_capabilities(self) -> None:
        """Test coordinator exposes capabilities of all agents."""
        coordinator = TravelCoordinator()
        capabilities = coordinator.get_capabilities()

        assert "coordinator" in capabilities
        assert "agents" in capabilities
        assert "execution_phases" in capabilities["coordinator"]

        # Should have capabilities for implemented agents
        assert "culture" in capabilities["agents"]
        assert "gastronomy" in capabilities["agents"]

    @patch.object(CultureAgent, "process_request")
    @patch.object(GastronomyAgent, "process_request")
    def test_coordinator_agent_execution(self, mock_gastro, mock_culture) -> None:
        """Test coordinator executes agents and collects responses."""
        # Mock successful agent responses
        from src.agents.schemas import AgentMessage, MessageType

        mock_culture.return_value = AgentMessage(
            message_id="culture-1",
            sender=AgentType.CULTURE,
            recipient=AgentType.COORDINATOR,
            message_type=MessageType.RESPONSE,
            correlation_id="test-123",
            payload={
                "culture_insight": {"location": "Tokyo", "cultural_highlights": []}
            },
        )

        mock_gastro.return_value = AgentMessage(
            message_id="gastro-1",
            sender=AgentType.GASTRONOMY,
            recipient=AgentType.COORDINATOR,
            message_type=MessageType.RESPONSE,
            correlation_id="test-123",
            payload={
                "gastronomy_recommendation": {
                    "location": "Tokyo",
                    "signature_dishes": [],
                }
            },
        )

        coordinator = TravelCoordinator()

        query = TravelQuery(
            destination="Tokyo",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=5),
        )

        with patch.object(
            coordinator, "_synthesize_responses", return_value="Synthesized plan"
        ):
            result = coordinator.coordinate_travel_planning(query, "session-123")

        assert result["status"] == "completed"
        assert AgentType.CULTURE in result["completed_agents"]
        assert AgentType.GASTRONOMY in result["completed_agents"]
        assert "final_recommendations" in result

        # Verify agents were called with correct parameters
        mock_culture.assert_called_once()
        mock_gastro.assert_called_once()


class TestTravelPlanningService:
    """Test travel planning service integration."""

    def test_service_initialization(self) -> None:
        """Test service initializes with coordinator."""
        service = TravelPlanningService()

        assert service.coordinator is not None
        assert isinstance(service.coordinator, TravelCoordinator)

    def test_service_health_check(self) -> None:
        """Test service health check."""
        service = TravelPlanningService()
        health = service.get_service_health()

        assert health["service_status"] == "healthy"
        assert "multi_agent_system" in health
        assert "timestamp" in health

    def test_service_capabilities(self) -> None:
        """Test service exposes capabilities."""
        service = TravelPlanningService()
        capabilities = service.get_service_capabilities()

        assert capabilities["service_name"] == "TravelPlanningService"
        assert "supported_destinations" in capabilities
        assert "supported_travel_styles" in capabilities
        assert "multi_agent_capabilities" in capabilities

    def test_parse_travel_request_destination_extraction(self) -> None:
        """Test travel request parsing extracts destinations correctly."""
        service = TravelPlanningService()

        # Test Tokyo detection
        query = service._parse_travel_request("I want to visit Tokyo, Japan")
        assert query.destination == "Tokyo"

        # Test London detection
        query = service._parse_travel_request("Trip to London, England")
        assert query.destination == "London"

        # Test default destination
        query = service._parse_travel_request("Plan my vacation")
        assert query.destination == "Paris"  # Default

    def test_parse_travel_request_budget_extraction(self) -> None:
        """Test travel request parsing extracts budget correctly."""
        service = TravelPlanningService()

        # Test budget detection
        query = service._parse_travel_request("cheap trip to Tokyo")
        assert query.budget_range == TravelBudgetRange.BUDGET

        # Test luxury detection
        query = service._parse_travel_request("luxury vacation to Paris")
        assert query.budget_range == TravelBudgetRange.LUXURY

        # Test default budget
        query = service._parse_travel_request("trip to Rome")
        assert query.budget_range == TravelBudgetRange.MODERATE

    def test_parse_travel_request_dietary_restrictions(self) -> None:
        """Test travel request parsing extracts dietary restrictions."""
        service = TravelPlanningService()

        query = service._parse_travel_request(
            "vegetarian trip to Tokyo with gluten-free options"
        )
        assert "vegetarian" in query.dietary_restrictions
        assert "gluten-free" in query.dietary_restrictions

        query = service._parse_travel_request("vegan and halal food in London")
        assert "vegan" in query.dietary_restrictions
        assert "halal" in query.dietary_restrictions
