import json
import os

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from .rate_limiter import rate_limiter

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API_KEYS_FILE = os.path.join(BASE_DIR, "api_keys.json")


def _load_api_keys() -> list[dict]:
    """Loads client API keys from JSON file."""
    with open(API_KEYS_FILE, "r") as f:
        data = json.load(f)
    return data["clients"]


def verify_api_key(api_key: str = Security(API_KEY_HEADER)) -> dict:
    """
    Dependency function — injected into every protected route.
    Returns the client dict if valid, raises 401 if not.
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key. Include X-API-Key in your request headers.",
        )

    clients = _load_api_keys()

    for client in clients:
        if client["api_key"] == api_key:
            if not client["active"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="API key has been deactivated. Contact support.",
                )
            rate_limiter.check_and_increment(
                client_id=client["client_id"],
                daily_limit=client["daily_limit"],
            )
            return client  # returns client info — available in your route if needed

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid API key.",
    )
