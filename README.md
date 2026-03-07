# RAG API

A Retrieval-Augmented Generation (RAG) API built with FastAPI. Ingest documents, store embeddings in Pinecone, and query them using Groq LLMs with context-aware responses.

## Tech Stack

- **FastAPI** — API framework
- **Pinecone** — Vector database
- **Groq** — LLM provider (Llama 3.3 70B)
- **HuggingFace** — Embeddings (`all-MiniLM-L6-v2`)
- **LangChain** — Orchestration

## Project Structure

```
RAG/
├── main.py                  # App entry point & lifespan setup
├── routers/
│   ├── ingest.py            # POST /rag/ingest
│   └── query.py             # POST /rag/query
├── schemas/
│   └── rag_schema.py        # Request/response models
├── services/
│   ├── embedder.py          # HuggingFace embeddings
│   ├── ingestion_service.py # Document loading, chunking & storage
│   ├── rag_service.py       # Retrieval & LLM query logic
│   └── systemprompt.txt     # System prompt template
├── middleware/
│   └── auth.py              # API key authentication middleware
├── data/                    # Documents to ingest
├── .env                     # Environment variables
└── pyproject.toml           # Dependencies (managed by uv)
```

## Setup

### 1. Install dependencies

```bash
uv sync
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

```env
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=your-index-name
```

### 3. Run the server

```bash
uv run uvicorn main:app --host 127.0.0.1 --port 8001
```

The API will be available at `http://127.0.0.1:8001`.

## API Endpoints

| Method | Endpoint      | Description                    |
| ------ | ------------- | ------------------------------ |
| `GET`  | `/`           | Root — confirms API is running |
| `GET`  | `/health`     | Health check                   |
| `GET`  | `/docs`       | Swagger UI (interactive docs)  |
| `POST` | `/rag/ingest` | Ingest documents from a folder |
| `POST` | `/rag/query`  | Query ingested documents       |

### Ingest Documents

```bash
curl -X POST http://127.0.0.1:8001/rag/ingest \
  -H "Content-Type: application/json" \
  -d '{"docs_folder": "data"}'
```

**Response:**

```json
{
  "message": "Documents ingested successfully",
  "chunks_stored": 42
}
```

Supported file types: `.pdf`, `.docx`, `.txt`

### Query Documents

```bash
curl -X POST http://127.0.0.1:8001/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is this document about?"}'
```

**Response:**

```json
{
  "response": "The document discusses...",
  "model": "llama-3.3-70b-versatile",
  "source": ["document.pdf"]
}
```

**Optional parameters:**

| Parameter     | Default                   | Description                  |
| ------------- | ------------------------- | ---------------------------- |
| `model`       | `llama-3.3-70b-versatile` | Groq model to use            |
| `top_k`       | `5`                       | Number of chunks to retrieve |
| `max_tokens`  | `500`                     | Max tokens in response       |
| `temperature` | `0.7`                     | LLM temperature              |

## Authentication

All endpoints are protected with API key authentication.

Include your API key in every request header:
```
X-API-Key: your-api-key-here
```

| Status Code | Meaning |
|---|---|
| `401` | Missing or invalid API key |
| `403` | API key is deactivated |

Client keys are managed in `api_keys.json` during development (see `api_keys.example.json` for structure).