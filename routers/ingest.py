from fastapi import APIRouter, HTTPException, Request
from schemas.rag_schema import IngestRequest, IngestResponse
from services.ingestion_service import IngestionService

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
async def ingest(request: IngestRequest, req: Request):
    try:
        ingestion_service = IngestionService(req.app.state.embedder)
        chunks_stored = ingestion_service.ingest(request.docs_folder)
        return IngestResponse(
            message="Documents ingested successfully", chunks_stored=chunks_stored
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
