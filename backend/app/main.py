from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.services.redirect_service import get_active_short_url
from app.services.cache_service import get_cached_url, set_cached_url

from app.api.schemas import ShortenRequest, ShortenResponse
from app.services.shorten_service import create_short_url
import os
from redis import Redis
from app.middleware.rate_limit import RateLimitMiddleware

app = FastAPI(title="URL Shortener")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # frontend dev
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




redis = Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=6379,
    decode_responses=True,
)

app.add_middleware(
    RateLimitMiddleware,
    redis=redis,
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def run_check():
    return {"status": "running"}

@app.get("/{short_code}")
def redirect(short_code: str, db: Session = Depends(get_db)):
    # 1️⃣ Try Redis
    cached_url = get_cached_url(short_code)
    if cached_url:
        return RedirectResponse(cached_url, status_code=302)

    # 2️⃣ DB fallback
    record = get_active_short_url(db, short_code)
    if not record:
        raise HTTPException(status_code=404, detail="Short URL not found")

    # 3️⃣ Backfill cache
    set_cached_url(short_code, record.original_url, record.expires_at)

    return RedirectResponse(record.original_url, status_code=302)

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

@app.post("/api/shorten", response_model=ShortenResponse)
def shorten_url(payload: ShortenRequest, db: Session = Depends(get_db)):
    # expires_at = datetime.now(timezone.utc) + timedelta(days=os.getenv("DEFAULT_EXPIRY_DAYS"))
    record = create_short_url(
        db=db,
        original_url=str(payload.original_url),
        # expires_at=expires_at,
    )

    return {
        "short_code": record.short_code,
        "short_url": f"{BASE_URL}/{record.short_code}",
    }
