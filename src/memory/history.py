from __future__ import annotations

from langchain_community.chat_message_histories import SQLChatMessageHistory
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from core.config import settings

_engine: Engine | None = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = create_engine(f"sqlite:///{settings.SQLITE_PATH}")
    return _engine


# Per-conversation memory using SQLAlchemy-backed history
def message_history(session_id: str) -> SQLChatMessageHistory:
    engine = get_engine()
    return SQLChatMessageHistory(session_id=session_id, connection=engine)


# Simple health check
def ensure_db():
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(text("select 1"))
