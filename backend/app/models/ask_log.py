from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AskLog(Base):
    """One row per question, including refusals and failures."""

    __tablename__ = "ask_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
    question: Mapped[str] = mapped_column(Text)
    # Set when the question was limited to one video.
    youtube_id: Mapped[str | None] = mapped_column(String(11))
    outcome: Mapped[str] = mapped_column(String(32))
    # [{"chunk_id": 1, "score": 0.73}, ...] in rank order.
    retrieved: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)
    answer: Mapped[str | None] = mapped_column(Text)
    error: Mapped[str | None] = mapped_column(Text)
    model: Mapped[str | None] = mapped_column(String(100))
    retrieval_ms: Mapped[int]
    latency_ms: Mapped[int]
    input_tokens: Mapped[int | None]
    output_tokens: Mapped[int | None]
