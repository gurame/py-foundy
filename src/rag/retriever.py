from __future__ import annotations

import chromadb
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from core.config import settings
from core.providers import embeddings_factory


def get_retriever(k: int = 4):
    """Get ChromaDB retriever in local or client mode based on configuration."""
    if settings.CHROMA_USE_LOCAL:
        # Local persistence mode (legacy)
        vs = Chroma(
            persist_directory=str(settings.VECTORSTORE_PATH),
            embedding_function=embeddings_factory(),
        )
    else:
        # Client mode for containerized ChromaDB
        client = chromadb.HttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
        vs = Chroma(
            client=client,
            collection_name="documents",  # Default collection name
            embedding_function=embeddings_factory(),
        )
    return vs.as_retriever(search_kwargs={"k": k})


def retrieve(query: str, k: int = 4) -> list[Document]:
    return get_retriever(k).invoke(query)
