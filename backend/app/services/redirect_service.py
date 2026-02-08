from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.short_url import ShortURL

def get_active_short_url(db: Session, short_code: str) -> ShortURL | None:
    record = (
        db.query(ShortURL)
        .filter(
            ShortURL.short_code == short_code,
            ShortURL.is_active == True
        )
        .first()
    )

    if not record:
        return None

    if record.expires_at and record.expires_at <= datetime.now(timezone.utc):
        return None

    return record


# from sqlalchemy.orm import Session
# from app.models.short_url import ShortURL

# def get_active_short_url(db: Session, short_code: str) -> ShortURL | None:
#     return (
#         db.query(ShortURL)
#         .filter(
#             ShortURL.short_code == short_code,
#             ShortURL.is_active == True
#         )
#         .first()
#     )
