"""Sliding-window rate limit per user_id in Redis (Part 6 — CODE_LAB Step 5)."""
import time
import uuid

from fastapi import HTTPException

from app.config import settings
from app.redis_client import get_redis


def check_rate_limit(user_id: str) -> None:
    """Raises HTTP 429 if user_id exceeds RATE_LIMIT_PER_MINUTE in a 60s window."""
    r = get_redis()
    key = f"ratelimit:{user_id}"
    now = time.time()
    window_sec = 60.0

    pipe = r.pipeline()
    pipe.zremrangebyscore(key, 0, now - window_sec)
    pipe.zcard(key)
    _, count = pipe.execute()

    if count >= settings.rate_limit_per_minute:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded: {settings.rate_limit_per_minute} requests per minute",
            headers={"Retry-After": "60"},
        )

    r.zadd(key, {str(uuid.uuid4()): now})
    r.expire(key, int(window_sec) + 10)
