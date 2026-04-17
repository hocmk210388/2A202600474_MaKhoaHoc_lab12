"""Monthly spend guard per user_id in Redis (Part 6 — CODE_LAB Step 6)."""
from datetime import datetime, timezone

from fastapi import HTTPException

from app.config import settings
from app.redis_client import get_redis


def _month_key(user_id: str) -> str:
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    return f"budget:{user_id}:{month}"


def assert_budget_allows(user_id: str, estimated_cost_usd: float) -> None:
    """Raises HTTP 402 if monthly spend + estimate would exceed MONTHLY_BUDGET_USD."""
    if estimated_cost_usd <= 0:
        return
    r = get_redis()
    key = _month_key(user_id)
    spent = float(r.get(key) or 0.0)
    if spent + estimated_cost_usd > settings.monthly_budget_usd:
        raise HTTPException(
            status_code=402,
            detail=(
                f"Monthly budget exceeded for user (limit ${settings.monthly_budget_usd:.2f} USD). "
                "Try again next month or contact support."
            ),
        )


def record_spend(user_id: str, cost_usd: float) -> None:
    if cost_usd <= 0:
        return
    r = get_redis()
    key = _month_key(user_id)
    r.incrbyfloat(key, cost_usd)
    # Expire after ~40 days so keys roll off automatically
    r.expire(key, 40 * 24 * 3600)
