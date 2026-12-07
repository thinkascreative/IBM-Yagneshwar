"""
compliance_agent.py
Compliance Checker Agent — verifies a document or business description
against a specified set of regulations (GDPR, HIPAA, SOX, CCPA, etc.).
"""
from typing import Any
from models.watsonx_llm import get_llm
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from parsers.document_parser import DocumentParser

SUPPORTED_REGULATIONS = [
    "GDPR", "HIPAA", "CCPA", "SOX", "PCI-DSS",
    "ADA", "FCRA", "COPPA", "GLBA", "FERPA",
]

COMPLIANCE_PROMPT = PromptTemplate(
    input_variables=["regulation", "document_text"],
    template="""You are a compliance expert specializing in {regulation}.

Analyze the following document/description and determine its compliance with {regulation}.

For each compliance area, indicate:
- Status: COMPLIANT / NON-COMPLIANT / UNCLEAR / NOT APPLICABLE
- Finding: What was found
- Recommendation: What action is needed (if any)

Also provide an overall compliance score from 0–100.

Format as JSON:
{{
  "regulation": "{regulation}",
  "overall_score": <0-100>,
  "overall_status": "COMPLIANT|PARTIALLY_COMPLIANT|NON_COMPLIANT",
  "findings": [
    {{
      "area": "...",
      "status": "COMPLIANT|NON-COMPLIANT|UNCLEAR|NOT_APPLICABLE",
      "finding": "...",
      "recommendation": "..."
    }}
  ],
  "critical_gaps": ["..."],
  "summary": "..."
}}

Document/Description:
{document_text}

Compliance Analysis (JSON only):""",
)


class ComplianceCheckerAgent:
    """Checks compliance of a document against specified regulations."""

    name = "Compliance Checker Agent"
    description = "Verifies adherence to regulations like GDPR, HIPAA, CCPA, SOX, and more."

    def __init__(self):
        self.llm = get_llm(temperature=0.05)

    def run(self, document_text: str, regulation: str = "GDPR") -> dict[str, Any]:
        regulation = regulation.upper()
        if regulation not in SUPPORTED_REGULATIONS:
            return {
                "agent": self.name,
                "error": f"Unsupported regulation '{regulation}'. Supported: {', '.join(SUPPORTED_REGULATIONS)}",
            }

        chain = LLMChain(llm=self.llm, prompt=COMPLIANCE_PROMPT)
        raw = chain.run(regulation=regulation, document_text=document_text[:6000])
        result = DocumentParser._safe_json(raw)

        return {
            "agent": self.name,
            "regulation": regulation,
            "analysis": result,
            "supported_regulations": SUPPORTED_REGULATIONS,
            "disclaimer": "⚠️ This compliance check is indicative only. Engage a certified compliance professional for formal assessment.",
        }
