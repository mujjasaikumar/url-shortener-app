from pydantic import BaseModel, HttpUrl
from datetime import datetime

class ShortenRequest(BaseModel):
    original_url: HttpUrl
    # expires_at: datetime | None = None

class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
