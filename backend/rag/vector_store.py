"""
vector_store.py
Manages the ChromaDB vector store: ingestion and retrieval.
"""
import os
from typing import List

from langchain_chroma import Chroma
from langchain.schema import Document

from models.watsonx_llm import get_embeddings
from rag.document_loader import load_documents, split_documents
from config import CHROMA_PERSIST_DIR

COLLECTION_NAME = "legal_corpus"
_store: Chroma | None = None


def _get_store() -> Chroma:
    global _store
    if _store is None:
        embeddings = get_embeddings()
        _store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=CHROMA_PERSIST_DIR,
        )
    return _store


def ingest_documents(source_dir: str) -> int:
    """Load, split, and embed all documents in source_dir into ChromaDB."""
    docs = load_documents(source_dir)
    if not docs:
        print("[VectorStore] No documents found.")
        return 0
    chunks = split_documents(docs)
    embeddings = get_embeddings()
    store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_PERSIST_DIR,
    )
    global _store
    _store = store
    print(f"[VectorStore] Ingested {len(chunks)} chunks into ChromaDB.")
    return len(chunks)


def ingest_text_chunks(chunks: List[Document]) -> None:
    """Add pre-split chunks (e.g. from an uploaded file) directly into the store."""
    store = _get_store()
    store.add_documents(chunks)


def get_retriever(k: int = 5):
    """Return a LangChain retriever over the legal corpus."""
    store = _get_store()
    return store.as_retriever(search_type="similarity", search_kwargs={"k": k})
