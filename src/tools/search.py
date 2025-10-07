from __future__ import annotations

from langchain_core.tools import tool


# Placeholder search tool. Replace with Tavily/SerpAPI/etc. if keys are available.
@tool("search_web")
def search_web(query: str) -> str:
    """Pretend to search the web and return a stubbed string.
    Replace with a real web search integration in production.
    """
    return f"[search results for]: {query}"
