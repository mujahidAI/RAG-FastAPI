from collections import defaultdict
from datetime import date

from fastapi import HTTPException, status


class RateLimiter:
    def __init__(self):
        self._requests: dict = defaultdict(lambda: {"count": 0, "date": date.today()})

    def check_and_increment(self, client_id: str, daily_limit: int) -> None:
        """
        Checks if client has exceeded their daily limit.
        Resets count if it's a new day.
        Raises 429 if limit exceeded.
        """
        record = self._requests[client_id]
        today = date.today()

        # reset count if it's a new day
        if record["date"] != today:
            record["date"] = today
            record["count"] = 0
        # check limit
        if record["count"] >= daily_limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily request limit of {daily_limit} exceeded. Resets at midnight.",
            )
        # increment count
        record["count"] += 1

    def get_usage(self, client_id: str, daily_limit: int) -> dict:
        """Returns current usage info for a client."""
        record = self._requests[client_id]
        today = date.today()

        if record["date"] != today:
            return {
                "used": 0,
                "limit": daily_limit,
                "remaining": daily_limit,
            }

        used = record["count"]
        return {
            "used": used,
            "limit": daily_limit,
            "remaining": max(0, daily_limit - used),
        }


rate_limiter = RateLimiter()
