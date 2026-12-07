"""
case_research_agent.py
Case Research Agent — finds relevant legal judgments, precedents,
and case summaries based on a legal topic or question.
Uses both RAG (from ingested case law) and watsonx knowledge.
"""
from typing import Any
from models.watsonx_llm import get_llm
from rag.vector_store import get_retriever
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from parsers.document_parser import DocumentParser

CASE_RESEARCH_PROMPT = PromptTemplate(
    input_variables=["topic", "retrieved_context"],
    template="""You are a legal research assistant with knowledge of case law and legal precedents.

The user is researching the following legal topic: {topic}

Retrieved context from the legal database:
{retrieved_context}

Based on the context and your legal knowledge, provide:

1. RELEVANT CASES: List any relevant landmark cases or judgments related to the topic.
   For each case include: case name, year, court, key ruling, and relevance.
2. LEGAL PRINCIPLES: What key legal principles apply to this topic?
3. CURRENT LEGAL LANDSCAPE: Briefly describe the current state of law on this topic.
4. RESEARCH TIPS: Suggest where the user can find more information (e.g. legal databases).

Format as JSON:
{{
  "relevant_cases": [
    {{
      "name": "...",
      "year": "...",
      "court": "...",
      "key_ruling": "...",
      "relevance": "..."
    }}
  ],
  "legal_principles": ["..."],
  "current_landscape": "...",
  "research_tips": ["..."],
  "disclaimer": "These are general legal research results. Verify all cases through official legal databases."
}}

Case Research (JSON only):""",
)


class CaseResearchAgent:
    """Fetches relevant judgments and case summaries for a legal topic."""

    name = "Case Research Agent"
    description = "Finds relevant legal precedents, judgments, and case summaries."

    def __init__(self):
        self.llm = get_llm(temperature=0.1)
        self._retriever = None

    def _get_retriever(self):
        if self._retriever is None:
            self._retriever = get_retriever(k=6)
        return self._retriever

    def run(self, topic: str) -> dict[str, Any]:
        # Retrieve relevant docs from corpus
        try:
            retriever = self._get_retriever()
            docs = retriever.invoke(topic)
            retrieved_context = "\n\n".join(
                f"[Source: {d.metadata.get('source_file', 'unknown')}]\n{d.page_content[:400]}"
                for d in docs
            )
        except Exception:
            retrieved_context = "No relevant documents found in the local corpus."

        chain = LLMChain(llm=self.llm, prompt=CASE_RESEARCH_PROMPT)
        raw = chain.run(topic=topic, retrieved_context=retrieved_context)
        result = DocumentParser._safe_json(raw)

        return {
            "agent": self.name,
            "topic": topic,
            "research": result,
            "disclaimer": "⚠️ Always verify case citations through official legal databases (e.g., Westlaw, LexisNexis, Google Scholar).",
        }
