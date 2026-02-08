from datetime import datetime, timezone
from app.core.redis_client import redis_client

DEFAULT_TTL_SECONDS = 60 * 60 * 24 * 30  # 30 days

def get_cached_url(short_code: str) -> str | None:
    return redis_client.get(f"short:{short_code}")

def set_cached_url(short_code: str, original_url: str, expires_at=None):
    key = f"short:{short_code}"

    if expires_at:
        ttl = int((expires_at - datetime.now(timezone.utc)).total_seconds())
        if ttl > 0:
            redis_client.setex(key, ttl, original_url)
    else:
        redis_client.setex(key, DEFAULT_TTL_SECONDS, original_url)

