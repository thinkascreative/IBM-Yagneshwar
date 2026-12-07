"""
orchestrator.py
Master Orchestrator Agent — classifies the user's intent and routes
the request to the appropriate specialized agent.
Also manages multi-turn conversation history.
"""
from typing import Any
from models.watsonx_llm import get_llm
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from parsers.document_parser import DocumentParser

INTENT_CLASSIFICATION_PROMPT = PromptTemplate(
    input_variables=["user_message"],
    template="""You are an intelligent routing agent for a Legal AI system.
Classify the following user message into exactly ONE of these intents:

- RAG_QA: User is asking a general legal question (e.g. "What is a non-disclosure agreement?", "What are my rights as a tenant?")
- CONTRACT_REVIEW: User wants a contract or document reviewed (e.g. "Review this contract", "Check this agreement")
- COMPLIANCE_CHECK: User wants compliance verification (e.g. "Is my privacy policy GDPR compliant?", "Check HIPAA compliance")
- CASE_RESEARCH: User wants to find legal cases or precedents (e.g. "Find cases about wrongful termination", "What are precedents for data breach?")
- GENERAL_CHAT: Greeting, clarification, or out-of-scope message

Respond with ONLY the intent label (one of the five above). Nothing else.

User message: {user_message}

Intent:""",
)

CONVERSATIONAL_PROMPT = PromptTemplate(
    input_variables=["history", "user_message"],
    template="""You are a helpful, empathetic, and knowledgeable Legal AI Assistant powered by IBM watsonx.
Your role is to make legal concepts accessible to everyone.

IMPORTANT: You provide legal INFORMATION only, not legal ADVICE. Always remind users to consult a licensed attorney for their specific situation.

Conversation history:
{history}

User: {user_message}

Assistant (be empathetic, clear, and professional):""",
)


class Orchestrator:
    """Routes queries to the appropriate specialized agent and manages conversation."""

    def __init__(self):
        self.llm = get_llm(temperature=0.1)
        self.conversation_history: list[dict] = []
        self._agents: dict[str, Any] = {}

    def _get_agent(self, intent: str):
        """Lazy-load agents on first use."""
        if intent not in self._agents:
            if intent == "RAG_QA":
                from agents.rag_agent import RAGAgent
                self._agents[intent] = RAGAgent()
            elif intent == "CONTRACT_REVIEW":
                from agents.contract_agent import ContractReviewerAgent
                self._agents[intent] = ContractReviewerAgent()
            elif intent == "COMPLIANCE_CHECK":
                from agents.compliance_agent import ComplianceCheckerAgent
                self._agents[intent] = ComplianceCheckerAgent()
            elif intent == "CASE_RESEARCH":
                from agents.case_research_agent import CaseResearchAgent
                self._agents[intent] = CaseResearchAgent()
        return self._agents.get(intent)

    def classify_intent(self, message: str) -> str:
        chain = LLMChain(llm=self.llm, prompt=INTENT_CLASSIFICATION_PROMPT)
        intent = chain.run(user_message=message).strip().upper()
        valid = {"RAG_QA", "CONTRACT_REVIEW", "COMPLIANCE_CHECK", "CASE_RESEARCH", "GENERAL_CHAT"}
        return intent if intent in valid else "GENERAL_CHAT"

    def chat(self, message: str, document_text: str = "", regulation: str = "GDPR") -> dict[str, Any]:
        """
        Main entry point.
        - message: the user's text
        - document_text: optional uploaded document content
        - regulation: optional regulation name for compliance checks
        """
        intent = self.classify_intent(message)

        # Append user turn to history
        self.conversation_history.append({"role": "user", "content": message})

        result: dict[str, Any] = {"intent": intent}

        if intent == "CONTRACT_REVIEW" and document_text:
            agent = self._get_agent("CONTRACT_REVIEW")
            result.update(agent.run(document_text))

        elif intent == "COMPLIANCE_CHECK" and document_text:
            agent = self._get_agent("COMPLIANCE_CHECK")
            result.update(agent.run(document_text, regulation=regulation))

        elif intent == "CASE_RESEARCH":
            agent = self._get_agent("CASE_RESEARCH")
            result.update(agent.run(message))

        elif intent == "RAG_QA":
            agent = self._get_agent("RAG_QA")
            result.update(agent.run(message))

        else:
            # General conversational fallback
            history_str = "\n".join(
                f"{turn['role'].capitalize()}: {turn['content']}"
                for turn in self.conversation_history[-8:]
            )
            chain = LLMChain(llm=self.llm, prompt=CONVERSATIONAL_PROMPT)
            answer = chain.run(history=history_str, user_message=message).strip()
            result["agent"] = "Conversational Assistant"
            result["answer"] = answer
            result["disclaimer"] = "⚠️ This is legal information only, not legal advice."

        # Append assistant turn
        self.conversation_history.append({
            "role": "assistant",
            "content": result.get("answer") or result.get("summary") or "Analysis complete.",
        })

        return result

    def reset_conversation(self):
        self.conversation_history = []
