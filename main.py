import os
from dotenv import load_dotenv

load_dotenv()
print("GROQ KEY:", os.getenv("GROQ_API_KEY"))
from contextlib import asynccontextmanager
from fastapi import FastAPI
from routers import ingest, query
from services.embedder import get_embedder


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.embedder = get_embedder()
    yield


app = FastAPI(
    title="RAG API",
    description="RAG API for document ingestion and querying",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(ingest.router, prefix="/rag", tags=["Ingestion"])
app.include_router(query.router, prefix="/rag", tags=["Query"])


@app.get("/")
async def root():
    return {"message": "RAG API is running"}


@app.get("/health")
async def health():
    return {"status": "ok"}
