"""Structured message schemas for multi-agent communication."""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class AgentType(str, Enum):
    """Types of specialized travel agents."""

    COORDINATOR = "coordinator"
    CULTURE = "culture"
    GASTRONOMY = "gastronomy"
    LOGISTICS = "logistics"
    ITINERARY = "itinerary"
    STORY = "story"


class MessageType(str, Enum):
    """Types of inter-agent messages."""

    REQUEST = "request"
    RESPONSE = "response"
    ERROR = "error"
    INFO = "info"


class TravelBudgetRange(str, Enum):
    """Budget categories for travel planning."""

    BUDGET = "budget"  # <$100/day
    MODERATE = "moderate"  # $100-300/day
    LUXURY = "luxury"  # >$300/day


class TravelStyle(str, Enum):
    """Travel style preferences."""

    CULTURAL = "cultural"
    ADVENTURE = "adventure"
    RELAXATION = "relaxation"
    FOOD_FOCUSED = "food_focused"
    BUSINESS = "business"
    FAMILY = "family"


class AgentMessage(BaseModel):
    """Base structure for inter-agent messages."""

    message_id: str = Field(..., description="Unique message identifier")
    sender: AgentType = Field(..., description="Sending agent type")
    recipient: AgentType = Field(..., description="Target agent type")
    message_type: MessageType = Field(..., description="Message classification")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    correlation_id: str = Field(..., description="Request correlation ID")
    payload: dict[str, Any] = Field(default_factory=dict)


class TravelQuery(BaseModel):
    """Initial travel request from user."""

    destination: str = Field(..., description="Primary destination")
    start_date: date = Field(..., description="Travel start date")
    end_date: date = Field(..., description="Travel end date")
    travelers: int = Field(default=1, ge=1, le=20)
    budget_range: TravelBudgetRange = Field(default=TravelBudgetRange.MODERATE)
    travel_style: list[TravelStyle] = Field(default_factory=list)
    dietary_restrictions: list[str] = Field(default_factory=list)
    special_requests: str = Field(default="", description="Additional requirements")


class CultureInsight(BaseModel):
    """Cultural information from Culture Agent."""

    location: str
    cultural_highlights: list[str]
    local_customs: list[str]
    best_visit_times: list[str]
    cultural_events: list[dict[str, Any]]
    language_tips: list[str]
    respect_guidelines: list[str]


class GastronomyRecommendation(BaseModel):
    """Food recommendations from Gastronomy Agent."""

    location: str
    signature_dishes: list[str]
    restaurant_recommendations: list[dict[str, Any]]
    street_food_spots: list[dict[str, Any]]
    dietary_accommodations: dict[str, list[str]]
    food_experiences: list[dict[str, Any]]
    cooking_classes: list[dict[str, Any]]


class LogisticsInfo(BaseModel):
    """Travel logistics from Logistics Agent."""

    transportation: dict[str, Any] = Field(default_factory=dict)
    accommodation: list[dict[str, Any]] = Field(default_factory=list)
    local_transport: dict[str, Any] = Field(default_factory=dict)
    booking_recommendations: list[dict[str, Any]] = Field(default_factory=list)
    travel_documents: list[str] = Field(default_factory=list)
    health_safety: list[str] = Field(default_factory=list)


class ItineraryDay(BaseModel):
    """Single day in an itinerary."""

    day: int
    date: date
    morning: list[dict[str, Any]] = Field(default_factory=list)
    afternoon: list[dict[str, Any]] = Field(default_factory=list)
    evening: list[dict[str, Any]] = Field(default_factory=list)
    meals: dict[str, dict[str, Any]] = Field(default_factory=dict)
    accommodation: dict[str, Any] = Field(default_factory=dict)
    estimated_cost: float = Field(default=0.0)
    travel_time: int = Field(default=0, description="Minutes of travel")


class TravelItinerary(BaseModel):
    """Complete travel itinerary from Itinerary Agent."""

    destination: str
    duration_days: int
    daily_plans: list[ItineraryDay]
    total_estimated_cost: float
    overview: str
    key_highlights: list[str]
    backup_plans: list[dict[str, Any]] = Field(default_factory=list)


class TravelStory(BaseModel):
    """Travel narrative from Story Agent."""

    title: str
    introduction: str
    daily_narratives: dict[int, str]  # day -> story
    cultural_insights_woven: list[str]
    food_journey: str
    memorable_moments: list[str]
    practical_tips_embedded: list[str]
    conclusion: str


class AgentCapabilities(BaseModel):
    """Declares agent capabilities and constraints."""

    agent_type: AgentType
    supported_inputs: list[str]
    output_format: str
    max_processing_time: int = Field(description="Max seconds")
    resource_limits: dict[str, int] = Field(default_factory=dict)
    dependencies: list[AgentType] = Field(default_factory=list)


class CoordinatorState(BaseModel):
    """State maintained by coordinator agent."""

    session_id: str
    travel_query: TravelQuery
    agent_responses: dict[AgentType, dict[str, Any]] = Field(default_factory=dict)
    current_phase: str = "planning"
    completed_agents: set[AgentType] = Field(default_factory=set)
    failed_agents: set[AgentType] = Field(default_factory=set)
    start_time: datetime = Field(default_factory=datetime.utcnow)
    deadline: datetime
    final_output: dict[str, Any] = Field(default_factory=dict)
