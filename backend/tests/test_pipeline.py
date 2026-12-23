"""Integration tests: see the session fixture in conftest.py."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.ingestion.pipeline import IngestResult, ingest_video
from app.ingestion.srt import Segment
from app.models import TranscriptSegment, Video


def run(db: Session, segments: list[Segment], title: str = "T") -> IngestResult:
    return ingest_video(
        db,
        youtube_id="abcdefghijk",
        title=title,
        source="test",
        caption_quality="human",
        caption_url="https://example.com/a.srt",
        segments=segments,
    )


def count(db: Session, model: type[Base]) -> int:
    return db.scalar(select(func.count()).select_from(model)) or 0


def test_rerun_changes_nothing(session: Session) -> None:
    segments = [Segment(0, 1, "a"), Segment(1, 2, "b")]
    assert run(session, segments) == IngestResult.CREATED
    ids = session.scalars(select(TranscriptSegment.id)).all()
    assert run(session, segments) == IngestResult.UNCHANGED
    assert session.scalars(select(TranscriptSegment.id)).all() == ids
    assert count(session, Video) == 1


def test_changed_captions_replace_old_segments(session: Session) -> None:
    run(session, [Segment(0, 1, "a"), Segment(1, 2, "b")])
    assert run(session, [Segment(0, 1, "fixed")]) == IngestResult.UPDATED
    assert session.scalars(select(TranscriptSegment.text)).all() == ["fixed"]


def test_title_change_keeps_segments(session: Session) -> None:
    segments = [Segment(0, 1, "a")]
    run(session, segments)
    ids = session.scalars(select(TranscriptSegment.id)).all()
    assert run(session, segments, title="New") == IngestResult.UPDATED
    assert session.scalars(select(TranscriptSegment.id)).all() == ids
