from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pydantic import SecretStr

from .config import settings


# Factory for Chat LLM
def llm_factory(provider: str | None = None) -> BaseChatModel:
    p = (provider or settings.LLM_PROVIDER).lower()
    # SecretStr
    if p == "openai":
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required for OpenAI provider")
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=SecretStr(settings.OPENAI_API_KEY),
            temperature=0.2,
        )
    if p == "anthropic":
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is required for Anthropic provider")
        return ChatAnthropic(
            model_name=settings.ANTHROPIC_MODEL,
            api_key=SecretStr(settings.ANTHROPIC_API_KEY),
            temperature=0.2,
            timeout=120,
            stop=["\n\nHuman:", "\n\nAssistant:"],
        )
    if p == "google":
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required for Google provider")
        return ChatGoogleGenerativeAI(
            model=settings.GOOGLE_MODEL,
            google_api_key=SecretStr(settings.GOOGLE_API_KEY),
            temperature=0.2,
        )
    raise ValueError(f"Unsupported provider: {p}")


# Factory for Embeddings (OpenAI as default, highly compatible)
def embeddings_factory() -> Embeddings:
    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is required for embeddings")
    return OpenAIEmbeddings(
        model=settings.EMBEDDINGS_MODEL, api_key=SecretStr(settings.OPENAI_API_KEY)
    )
