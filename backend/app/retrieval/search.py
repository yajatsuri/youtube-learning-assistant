from dataclasses import dataclass

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import Chunk, Video
from app.retrieval.embeddings import Embedder


@dataclass(frozen=True)
class SearchHit:
    chunk_id: int
    youtube_id: str
    title: str
    start_sec: float
    end_sec: float
    text: str
    score: float  # cosine similarity: higher is closer


def search(
    session: Session,
    embedder: Embedder,
    query: str,
    k: int = 5,
    youtube_id: str | None = None,
) -> list[SearchHit]:
    """Return the k chunks closest to the query, optionally within one video."""
    distance = Chunk.embedding.cosine_distance(embedder.embed_query(query))
    statement = (
        select(Chunk, Video, distance.label("distance"))
        .join(Video, Video.id == Chunk.video_id)
        .order_by(distance)
        .limit(k)
    )
    if youtube_id is not None:
        statement = statement.where(Video.youtube_id == youtube_id)
        # The HNSW index filters after searching, which can return fewer than k
        # rows. Iterative scan (pgvector 0.8+) keeps searching until it has k.
        session.execute(text("SET LOCAL hnsw.iterative_scan = strict_order"))

    return [
        SearchHit(
            chunk_id=chunk.id,
            youtube_id=video.youtube_id,
            title=video.title,
            start_sec=chunk.start_sec,
            end_sec=chunk.end_sec,
            text=chunk.text,
            score=1 - dist,
        )
        for chunk, video, dist in session.execute(statement)
    ]
