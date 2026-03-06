from pydantic import BaseModel
from typing import Optional


class IngestRequest(BaseModel):
    """Request schema for document ingestion."""

    docs_folder: str = "docs"


class IngestResponse(BaseModel):
    """Response schema for document ingestion results."""

    message: str
    chunks_stored: int


class QueryRequest(BaseModel):
    """Request schema for querying the RAG system."""

    query: str
    model: str = "llama-3.3-70b-versatile"
    top_k: int = 5
    max_tokens: int = 500
    temperature: float = 0.7


class QueryResponse(BaseModel):
    """Response schema for RAG system queries."""

    response: str
    model: str
    source: list[str]
