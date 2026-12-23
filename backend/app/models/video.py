from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(primary_key=True)
    youtube_id: Mapped[str] = mapped_column(String(11), unique=True)
    title: Mapped[str] = mapped_column(String(500))
    # Where the captions came from, e.g. "mit_ocw".
    source: Mapped[str] = mapped_column(String(32))
    # How the captions were made, e.g. "human" or "auto".
    caption_quality: Mapped[str] = mapped_column(String(32))
    caption_url: Mapped[str] = mapped_column(String(1000))
    # Fingerprint of the parsed captions; lets ingestion skip unchanged videos.
    content_hash: Mapped[str] = mapped_column(String(64))
    # Fingerprint of what the chunks were built from; None until indexed.
    index_hash: Mapped[str | None] = mapped_column(String(64))
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
