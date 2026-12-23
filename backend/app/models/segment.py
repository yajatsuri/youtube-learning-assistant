from sqlalchemy import CheckConstraint, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"
    __table_args__ = (
        UniqueConstraint("video_id", "seq", name="uq_segment_video_seq"),
        CheckConstraint(
            "start_sec >= 0 AND end_sec > start_sec", name="ck_segment_times"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id", ondelete="CASCADE"))
    seq: Mapped[int]
    start_sec: Mapped[float]
    end_sec: Mapped[float]
    text: Mapped[str] = mapped_column(Text)
