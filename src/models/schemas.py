from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Stable ID per user/session")
    message: str
    provider: str | None = Field(None, description="openai|anthropic|google")


class ChatResponse(BaseModel):
    session_id: str
    reply: str
