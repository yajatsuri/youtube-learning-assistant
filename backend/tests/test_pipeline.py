"""Integration tests: need a real Postgres, set TEST_DATABASE_URL to run them."""

import os
from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.ingestion.pipeline import IngestResult, ingest_video
from app.ingestion.srt import Segment
from app.models import TranscriptSegment, Video

URL = os.getenv("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="TEST_DATABASE_URL not set")


@pytest.fixture
def session() -> Iterator[Session]:
    assert URL
    engine = create_engine(URL)
    with engine.connect() as connection:
        # Everything, including table creation, is rolled back afterwards.
        # A temporary schema keeps the tests away from real data.
        transaction = connection.begin()
        connection.exec_driver_sql("CREATE SCHEMA pytest_tmp")
        connection.exec_driver_sql("SET LOCAL search_path TO pytest_tmp")
        Base.metadata.create_all(connection, checkfirst=False)
        with Session(bind=connection) as db:
            yield db
        transaction.rollback()
    engine.dispose()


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
