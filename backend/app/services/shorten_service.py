from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.models.short_url import ShortURL
from app.core.base62 import encode_base62, encode_base62_fixed_5, generate_short_code
from datetime import datetime, timedelta, timezone
import os
# from dotenv import load_dotenv
# load_dotenv()

def create_short_url(
    db: Session,
    original_url: str,
) -> ShortURL:
    expires_at = datetime.now(timezone.utc) + timedelta(days=int(os.getenv("DEFAULT_EXPIRY_DAYS")))
    # 1️⃣ Insert row without short_code
    record = ShortURL(
        original_url=original_url,
        expires_at=expires_at,
        is_active=True,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    # 2️⃣ Generate Base62 from ID
    # short_code = encode_base62(record.id)
    short_code = generate_short_code(record.id)

    # 3️⃣ Update row with short_code
    record.short_code = short_code
    db.commit()
    db.refresh(record)

    return record
