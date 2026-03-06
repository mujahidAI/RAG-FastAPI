from fastapi import APIRouter, HTTPException
from schemas.rag_schema import QueryRequest, QueryResponse
from services.rag_service import RAGService

router = APIRouter()
rag_service = RAGService()


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    try:
        result = rag_service.query(
            question=request.query,
            model_name=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            top_k=request.top_k,
        )
        return QueryResponse(
            response=result["response"],
            model=request.model,
            source=result["source"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
