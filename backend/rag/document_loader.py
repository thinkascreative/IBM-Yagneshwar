"""
document_loader.py
Loads PDF and DOCX files from a directory and splits them into chunks
suitable for embedding into the vector store.
"""
import os
from pathlib import Path
from typing import List

from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def load_documents(source_dir: str) -> List[Document]:
    """Recursively load all supported documents from source_dir."""
    docs: List[Document] = []
    source_path = Path(source_dir)

    for file_path in source_path.rglob("*"):
        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        try:
            if file_path.suffix.lower() == ".pdf":
                loader = PyPDFLoader(str(file_path))
            elif file_path.suffix.lower() == ".docx":
                loader = Docx2txtLoader(str(file_path))
            else:
                loader = TextLoader(str(file_path), encoding="utf-8")

            loaded = loader.load()
            for doc in loaded:
                doc.metadata["source_file"] = file_path.name
            docs.extend(loaded)
            print(f"[Loader] Loaded: {file_path.name} ({len(loaded)} pages/chunks)")
        except Exception as e:
            print(f"[Loader] Error loading {file_path.name}: {e}")

    return docs


def split_documents(docs: List[Document], chunk_size: int = 1000, chunk_overlap: int = 150) -> List[Document]:
    """Split documents into overlapping chunks for RAG."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    print(f"[Loader] Split into {len(chunks)} chunks from {len(docs)} documents.")
    return chunks
