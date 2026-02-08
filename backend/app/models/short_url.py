from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Text,
    Boolean,
    DateTime,
    func,
)
from app.models.base import Base

class ShortURL(Base):
    __tablename__ = "short_urls"

    id = Column(BigInteger, primary_key=True, index=True)
    short_code = Column(String(10), unique=True, index=True, nullable=True)
    original_url = Column(Text, nullable=False)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)
