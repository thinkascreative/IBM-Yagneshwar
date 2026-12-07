"""
main.py
FastAPI application — REST API for the AI Legal Aid Multi-Agent System.
"""
import io
import os
import tempfile
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agents.orchestrator import Orchestrator
from rag.vector_store import ingest_documents, ingest_text_chunks
from rag.document_loader import load_documents, split_documents

# ── App setup ──────────────────────────────────────────────────────────────────

app = FastAPI(
    title="AI Legal Aid Multi-Agent System",
    description="IBM watsonx-powered legal information assistant with specialized agents.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# One orchestrator per server instance (maintains conversation history)
orchestrator = Orchestrator()


# ── Request / Response models ──────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    document_text: Optional[str] = ""
    regulation: Optional[str] = "GDPR"


class IngestRequest(BaseModel):
    source_dir: str


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "system": "AI Legal Aid Multi-Agent System", "powered_by": "IBM watsonx"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}


@app.post("/chat", tags=["Chat"])
def chat(req: ChatRequest):
    """
    Main conversational endpoint.
    Routes to the appropriate agent based on intent.
    """
    try:
        result = orchestrator.chat(
            message=req.message,
            document_text=req.document_text or "",
            regulation=req.regulation or "GDPR",
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reset", tags=["Chat"])
def reset_conversation():
    """Reset the conversation history."""
    orchestrator.reset_conversation()
    return {"status": "conversation reset"}


@app.post("/upload-document", tags=["Documents"])
async def upload_document(
    file: UploadFile = File(...),
    regulation: str = Form("GDPR"),
    task: str = Form("review"),  # review | compliance | research | summary
):
    """
    Upload a PDF or DOCX for analysis.
    Automatically ingests into vector store and runs the requested analysis.
    """
    allowed = {".pdf", ".docx", ".txt"}
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Allowed: {', '.join(allowed)}")

    # Save to temp file
    content = await file.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Load + split
        docs = load_documents(os.path.dirname(tmp_path))
        # Filter to just this file
        docs = [d for d in docs if d.metadata.get("source_file", "") in (file.filename, os.path.basename(tmp_path))]
        if not docs:
            # Fallback: load directly
            from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
            if ext == ".pdf":
                docs = PyPDFLoader(tmp_path).load()
            elif ext == ".docx":
                docs = Docx2txtLoader(tmp_path).load()
            else:
                docs = TextLoader(tmp_path).load()

        full_text = "\n\n".join(d.page_content for d in docs)

        # Ingest into vector store
        chunks = split_documents(docs)
        ingest_text_chunks(chunks)

        # Route to appropriate task
        task_message_map = {
            "review": f"Review this contract document: {file.filename}",
            "compliance": f"Check compliance of this document: {file.filename}",
            "research": f"Research legal topic from this document: {file.filename}",
            "summary": f"Summarize this legal document: {file.filename}",
        }
        message = task_message_map.get(task, f"Analyze this document: {file.filename}")

        result = orchestrator.chat(
            message=message,
            document_text=full_text,
            regulation=regulation,
        )
        result["filename"] = file.filename
        result["pages"] = len(docs)
        result["chunks_ingested"] = len(chunks)
        return result

    finally:
        os.unlink(tmp_path)


@app.post("/ingest", tags=["Documents"])
def ingest(req: IngestRequest):
    """Ingest a directory of legal documents into the vector store."""
    try:
        count = ingest_documents(req.source_dir)
        return {"status": "success", "chunks_ingested": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/agents", tags=["Info"])
def list_agents():
    """List all available agents."""
    return {
        "agents": [
            {"name": "Q&A RAG Agent", "intent": "RAG_QA", "description": "Answers legal questions from the knowledge base"},
            {"name": "Contract Reviewer Agent", "intent": "CONTRACT_REVIEW", "description": "Reviews contracts for risks and issues"},
            {"name": "Compliance Checker Agent", "intent": "COMPLIANCE_CHECK", "description": "Checks compliance with regulations"},
            {"name": "Case Research Agent", "intent": "CASE_RESEARCH", "description": "Finds legal precedents and case summaries"},
            {"name": "Conversational Assistant", "intent": "GENERAL_CHAT", "description": "General legal Q&A and guidance"},
        ]
    }
