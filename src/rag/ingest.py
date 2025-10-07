from __future__ import annotations

import argparse
from pathlib import Path

import chromadb
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import Chroma

from core.config import settings
from core.providers import embeddings_factory


def load_docs(path: Path):
    """Load documents from text and markdown files in the given path."""
    files = list(path.rglob("*.txt")) + list(path.rglob("*.md"))
    print(f"Found {len(files)} files to process: {[f.name for f in files]}")
    for fp in files:
        yield from TextLoader(str(fp), encoding="utf-8").load()


def main(data_path: str):
    """Main ingestion function supporting both local and client mode."""
    path = Path(data_path)
    docs = list(load_docs(path))
    print(f"Loaded {len(docs)} documents")

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks")

    if settings.CHROMA_USE_LOCAL:
        # Local persistence mode (legacy)
        print(f"Using local ChromaDB: {settings.VECTORSTORE_PATH}")
        Chroma.from_documents(
            documents=chunks,
            embedding=embeddings_factory(),
            persist_directory=str(settings.VECTORSTORE_PATH),
        )
        print(f"Ingested {len(chunks)} chunks → {settings.VECTORSTORE_PATH}")
    else:
        # Client mode for containerized ChromaDB
        print(f"Using ChromaDB client: {settings.chroma_url}")
        client = chromadb.HttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )

        # Delete existing collection if it exists to ensure fresh ingestion
        try:
            client.delete_collection(name="documents")
            print("Deleted existing 'documents' collection")
        except Exception:
            print("No existing collection to delete")

        Chroma.from_documents(
            documents=chunks,
            embedding=embeddings_factory(),
            client=client,
            collection_name="documents",
        )
        print(f"Ingested {len(chunks)} chunks → ChromaDB at {settings.chroma_url}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", required=True)
    args = parser.parse_args()
    main(args.path)
