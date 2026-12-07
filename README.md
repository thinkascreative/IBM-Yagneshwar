# ⚖️ AI Legal Aid Multi-Agent System

> IBM watsonx-powered multi-agent system for democratizing access to legal knowledge.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    React Dashboard (Frontend)                │
│         Document Upload │ Chat │ Analysis │ Reports         │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST API
┌──────────────────────────▼──────────────────────────────────┐
│              Orchestrator Agent (FastAPI Backend)            │
│         Routes queries to the right specialized agent        │
└──┬───────────┬─────────────┬──────────────┬─────────────────┘
   │           │             │              │
┌──▼──┐  ┌────▼────┐  ┌─────▼───┐  ┌──────▼──────┐
│ RAG │  │Contract │  │Complian-│  │   Case      │
│ Q&A │  │Reviewer │  │ce Check │  │  Research   │
│Agent│  │  Agent  │  │  Agent  │  │    Agent    │
└──┬──┘  └────┬────┘  └─────┬───┘  └──────┬──────┘
   └──────────┴─────────────┴─────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                  IBM watsonx Foundation Models               │
│          granite-13b-chat  │  granite-13b-instruct           │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│          Vector Store (ChromaDB) + Legal Document Corpus     │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
IBM Rida/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── config.py                  # IBM watsonx credentials & settings
│   ├── agents/
│   │   ├── orchestrator.py        # Master routing agent
│   │   ├── rag_agent.py           # Q&A RAG Agent
│   │   ├── contract_agent.py      # Contract Reviewer Agent
│   │   ├── compliance_agent.py    # Compliance Checker Agent
│   │   └── case_research_agent.py # Case Research Agent
│   ├── rag/
│   │   ├── document_loader.py     # PDF/DOCX ingestion
│   │   ├── embeddings.py          # IBM watsonx embeddings
│   │   ├── vector_store.py        # ChromaDB vector store
│   │   └── retriever.py           # Retrieval chain
│   ├── parsers/
│   │   └── document_parser.py     # Contract/policy parser
│   ├── models/
│   │   └── watsonx_llm.py         # IBM watsonx LLM wrapper
│   └── requirements.txt
├── frontend/
│   ├── package.json
│   ├── public/
│   └── src/
│       ├── App.jsx
│       ├── components/
│       │   ├── Dashboard.jsx
│       │   ├── ChatAssistant.jsx
│       │   ├── DocumentUpload.jsx
│       │   ├── AnalysisResults.jsx
│       │   ├── AgentStatus.jsx
│       │   └── Disclaimer.jsx
│       ├── services/
│       │   └── api.js
│       └── index.css
├── data/
│   └── legal_corpus/              # Place legal PDFs here
├── docker-compose.yml
└── README.md
```

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- IBM watsonx account (API key + Project ID)

### 1. Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Fill in your IBM watsonx credentials in .env
uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 3. Ingest Legal Documents
```bash
cd backend
python -c "from rag.vector_store import ingest_documents; ingest_documents('./data/legal_corpus')"
```

## Environment Variables

```env
WATSONX_API_KEY=your_ibm_cloud_api_key
WATSONX_PROJECT_ID=your_watsonx_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL_ID=ibm/granite-13b-chat-v2
CHROMA_PERSIST_DIR=./chroma_db
```

## Agents

| Agent | Responsibility |
|---|---|
| **Orchestrator** | Routes user queries to the right agent |
| **RAG Q&A Agent** | Answers legal questions using retrieved context |
| **Contract Reviewer** | Flags risky clauses, missing terms, inconsistencies |
| **Compliance Checker** | Checks document against specified regulation set |
| **Case Research Agent** | Finds relevant judgments and precedents |

## Disclaimer

> This system provides legal **information**, not legal **advice**. Always consult a qualified lawyer for your specific situation.
