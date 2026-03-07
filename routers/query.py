from fastapi import APIRouter, Depends, HTTPException, Request
from schemas.rag_schema import QueryRequest, QueryResponse
from services.rag_service import RAGService
from middleware.auth import verify_api_key
router = APIRouter()


@router.post("/query", response_model=QueryResponse,dependencies=[Depends(verify_api_key)])
async def query(request: QueryRequest, req: Request):
    try:
        rag_service = RAGService(req.app.state.embedder)
        result = rag_service.query(
            query=request.query,
            model_name=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            top_k=request.top_k,
        )
        return QueryResponse(
            response=result["answer"],
            model=request.model,
            source=result["sources"],
        )
    except Exception as e:
        print(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
