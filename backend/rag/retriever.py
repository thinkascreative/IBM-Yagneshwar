"""
retriever.py
Builds a RAG chain: retriever + IBM watsonx LLM + prompt.
"""
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

from models.watsonx_llm import get_llm
from rag.vector_store import get_retriever

LEGAL_QA_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are a knowledgeable legal information assistant powered by IBM watsonx.
Use the following retrieved legal context to answer the user's question accurately and clearly.
Always add a disclaimer that this is legal information, not legal advice.

Context:
{context}

Question: {question}

Answer (be clear, structured, and use plain language):""",
)


def get_rag_chain() -> RetrievalQA:
    """Build and return a RetrievalQA chain over the legal corpus."""
    llm = get_llm()
    retriever = get_retriever(k=5)
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": LEGAL_QA_PROMPT},
    )
    return chain
