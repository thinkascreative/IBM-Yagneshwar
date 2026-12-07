"""
rag_agent.py
Q&A RAG Agent — answers legal questions using the vector-store-backed
retrieval chain over the ingested legal corpus.
"""
from typing import Any
from rag.retriever import get_rag_chain


class RAGAgent:
    """Answers user legal questions using Retrieval-Augmented Generation."""

    name = "Q&A RAG Agent"
    description = "Answers legal questions by retrieving relevant laws, regulations, and precedents."

    def __init__(self):
        self._chain = None  # lazy init

    def _get_chain(self):
        if self._chain is None:
            self._chain = get_rag_chain()
        return self._chain

    def run(self, query: str) -> dict[str, Any]:
        chain = self._get_chain()
        result = chain.invoke({"query": query})
        sources = []
        for doc in result.get("source_documents", []):
            sources.append({
                "source": doc.metadata.get("source_file", "unknown"),
                "page": doc.metadata.get("page", "N/A"),
                "excerpt": doc.page_content[:300],
            })
        return {
            "agent": self.name,
            "answer": result.get("result", "").strip(),
            "sources": sources,
            "disclaimer": "⚠️ This is legal information only, not legal advice. Consult a qualified lawyer for your specific situation.",
        }
