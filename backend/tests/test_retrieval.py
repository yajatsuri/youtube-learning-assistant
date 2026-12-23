"""Indexing and search on real pgvector, with a fake model."""

from collections.abc import Sequence

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ingestion.pipeline import ingest_video
from app.ingestion.srt import Segment
from app.models import EMBEDDING_DIM, Chunk, Video
from app.retrieval.indexing import index_video
from app.retrieval.search import search

WORDS = ["heap", "hash", "graph"]


class FakeEmbedder:
    """One direction per topic word, so the right answer is known."""

    name = "fake"
    calls = 0

    def embed_query(self, query: str) -> list[float]:
        vector = [float(word in query) for word in WORDS]
        return vector + [0.01] * (EMBEDDING_DIM - len(WORDS))

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        self.calls += 1
        return [self.embed_query(t) for t in texts]

    def too_long(self, texts: Sequence[str]) -> int:
        return 0


def add_video(db: Session, youtube_id: str, word: str) -> Video:
    ingest_video(
        db,
        youtube_id=youtube_id,
        title=word,
        source="test",
        caption_quality="human",
        caption_url="https://example.com/a.srt",
        segments=[Segment(0, 70, word)],
    )
    return db.scalars(select(Video).where(Video.youtube_id == youtube_id)).one()


def test_reindex_only_when_something_changed(session: Session) -> None:
    video, embedder = add_video(session, "aaaaaaaaaaa", "heap"), FakeEmbedder()
    assert index_video(session, video, embedder) == 1
    assert index_video(session, video, embedder) is None
    assert embedder.calls == 1
    video.content_hash = "changed"
    assert index_video(session, video, embedder) == 1
    assert session.scalar(select(func.count()).select_from(Chunk)) == 1


def test_search_ranks_and_scopes_by_video(session: Session) -> None:
    embedder = FakeEmbedder()
    for youtube_id, word in [("aaaaaaaaaaa", "heap"), ("bbbbbbbbbbb", "hash")]:
        index_video(session, add_video(session, youtube_id, word), embedder)

    hits = search(session, embedder, "hash")
    assert [h.title for h in hits] == ["hash", "heap"]
    assert hits[0].score == pytest.approx(1.0, abs=1e-6)
    scoped = search(session, embedder, "hash", youtube_id="aaaaaaaaaaa")
    assert [h.title for h in scoped] == ["heap"]


def test_refuses_to_truncate(session: Session) -> None:
    class TooSmall(FakeEmbedder):
        def too_long(self, texts: Sequence[str]) -> int:
            return len(texts)

    with pytest.raises(ValueError, match="too long"):
        index_video(session, add_video(session, "aaaaaaaaaaa", "heap"), TooSmall())
