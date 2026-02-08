import time
from fastapi import Request
from fastapi.responses import JSONResponse
from redis import Redis

class RateLimitMiddleware:
    def __init__(self, app, redis: Redis):
        self.app = app
        self.redis = redis

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope)
        path = scope["path"]
        ip = scope["client"][0]

        # ---- RULES ----
        if path.startswith("/api/shorten"):
            limit = 5
            window = 60
            key = f"rate:create:{ip}"
        elif path.startswith("/") and path != "/docs":
            limit = 100
            window = 60
            key = f"rate:redirect:{ip}"
        else:
            await self.app(scope, receive, send)
            return

        count = self.redis.incr(key)
        if count == 1:
            self.redis.expire(key, window)

        if count > limit:
            response = JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded"}
            )
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
