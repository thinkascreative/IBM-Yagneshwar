"""
document_parser.py
Parses uploaded contracts and legal documents to extract:
  - Key clauses
  - Obligations
  - Potential risk indicators
  - Important dates / deadlines
"""
import re
from typing import Any

from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

from models.watsonx_llm import get_llm

# ── Prompts ────────────────────────────────────────────────────────────────────

CLAUSE_EXTRACTION_PROMPT = PromptTemplate(
    input_variables=["document_text"],
    template="""You are a legal document analyst. Carefully read the following document and extract:

1. KEY CLAUSES: List the most important clauses with a brief explanation of each.
2. OBLIGATIONS: What are the obligations of each party?
3. IMPORTANT DATES/DEADLINES: Any specific dates or time-bound conditions.
4. TERMINATION CONDITIONS: Under what conditions can this agreement be terminated?
5. LIABILITY & INDEMNIFICATION: Summarize any liability clauses.

Format your response as structured JSON with these exact keys:
{{
  "key_clauses": [...],
  "obligations": {{"party_a": [...], "party_b": [...]}},
  "important_dates": [...],
  "termination_conditions": [...],
  "liability_summary": "..."
}}

Document:
{document_text}

Structured Analysis (JSON only):""",
)

RISK_ANALYSIS_PROMPT = PromptTemplate(
    input_variables=["document_text"],
    template="""You are a legal risk analyst. Analyze the following document for potential risks, red flags, 
and unfavorable terms that the reader should be aware of.

For each risk found, provide:
- Risk description
- Severity: HIGH / MEDIUM / LOW
- The specific clause or section that creates this risk
- Recommendation

Format as JSON:
{{
  "risks": [
    {{
      "description": "...",
      "severity": "HIGH|MEDIUM|LOW",
      "clause": "...",
      "recommendation": "..."
    }}
  ],
  "overall_risk_level": "HIGH|MEDIUM|LOW",
  "summary": "..."
}}

Document:
{document_text}

Risk Analysis (JSON only):""",
)

SUMMARY_PROMPT = PromptTemplate(
    input_variables=["document_text"],
    template="""Summarize the following legal document in plain, easy-to-understand English.
Avoid legal jargon. The summary should be readable by someone with no legal background.
Keep it under 200 words.

Document:
{document_text}

Plain-English Summary:""",
)


# ── Parser class ───────────────────────────────────────────────────────────────

class DocumentParser:
    def __init__(self):
        self.llm = get_llm(temperature=0.05)

    def extract_clauses(self, text: str) -> dict[str, Any]:
        chain = LLMChain(llm=self.llm, prompt=CLAUSE_EXTRACTION_PROMPT)
        raw = chain.run(document_text=text[:6000])  # token safety
        return self._safe_json(raw)

    def analyze_risks(self, text: str) -> dict[str, Any]:
        chain = LLMChain(llm=self.llm, prompt=RISK_ANALYSIS_PROMPT)
        raw = chain.run(document_text=text[:6000])
        return self._safe_json(raw)

    def summarize(self, text: str) -> str:
        chain = LLMChain(llm=self.llm, prompt=SUMMARY_PROMPT)
        return chain.run(document_text=text[:4000]).strip()

    def full_analysis(self, text: str) -> dict[str, Any]:
        """Run all analyses and return a combined result."""
        return {
            "summary": self.summarize(text),
            "clause_extraction": self.extract_clauses(text),
            "risk_analysis": self.analyze_risks(text),
        }

    @staticmethod
    def _safe_json(raw: str) -> dict[str, Any]:
        """Extract JSON from LLM output even if surrounded by markdown fences."""
        import json
        raw = raw.strip()
        # Strip markdown code fences if present
        match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", raw)
        if match:
            raw = match.group(1)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"raw_output": raw, "parse_error": "Could not parse JSON from model output"}
