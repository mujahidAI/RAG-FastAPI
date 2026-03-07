from fastapi import APIRouter, Depends

from middleware.auth import verify_api_key
from middleware.rate_limiter import rate_limiter

router = APIRouter(prefix="/usage", tags=["Usage"])


@router.get("/", dependencies=[Depends(verify_api_key)])
async def get_usage(client=Depends(verify_api_key)):
    usage = rate_limiter.get_usage(
        client_id=client["client_id"],
        daily_limit=client["daily_limit"],
    )
    return {
        "client": client["client_name"],
        "usage": usage,
    }
