"""
contract_agent.py
Contract Reviewer Agent — flags risks, missing clauses, and inconsistencies
in a provided contract document text.
"""
from typing import Any
from parsers.document_parser import DocumentParser
from models.watsonx_llm import get_llm
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

INCONSISTENCY_PROMPT = PromptTemplate(
    input_variables=["document_text"],
    template="""You are an expert contract review attorney. Review the following contract for:

1. MISSING STANDARD CLAUSES: Identify any standard clauses that are absent (e.g. dispute resolution, governing law, force majeure, confidentiality, IP ownership).
2. INCONSISTENCIES: Flag any contradictory or ambiguous terms within the contract.
3. ONE-SIDED TERMS: Highlight clauses that heavily favor one party.
4. VAGUE LANGUAGE: Identify language that is too vague and could lead to disputes.

Format your response as JSON:
{{
  "missing_clauses": ["..."],
  "inconsistencies": ["..."],
  "one_sided_terms": ["..."],
  "vague_language": ["..."],
  "recommendation": "..."
}}

Contract:
{document_text}

Review (JSON only):""",
)


class ContractReviewerAgent:
    """Reviews contracts for risks, missing clauses, and inconsistencies."""

    name = "Contract Reviewer Agent"
    description = "Flags risks, missing clauses, inconsistencies, and one-sided terms in contracts."

    def __init__(self):
        self.parser = DocumentParser()
        self.llm = get_llm(temperature=0.05)

    def run(self, document_text: str) -> dict[str, Any]:
        # Run full document analysis
        analysis = self.parser.full_analysis(document_text)

        # Run inconsistency / structural check
        chain = LLMChain(llm=self.llm, prompt=INCONSISTENCY_PROMPT)
        raw = chain.run(document_text=document_text[:6000])
        structural_review = DocumentParser._safe_json(raw)

        return {
            "agent": self.name,
            "summary": analysis["summary"],
            "clause_extraction": analysis["clause_extraction"],
            "risk_analysis": analysis["risk_analysis"],
            "structural_review": structural_review,
            "disclaimer": "⚠️ This review is for informational purposes only. Have a licensed attorney review any contract before signing.",
        }
