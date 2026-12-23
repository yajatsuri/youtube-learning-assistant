"""Chunk and embed one video. Safe to run again; callable from a script or a job."""

import hashlib

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.ingestion.srt import Segment
from app.models import EMBEDDING_DIM, Chunk, TranscriptSegment, Video
from app.retrieval.chunking import CHUNKER_VERSION, chunk_segments
from app.retrieval.embeddings import Embedder


def index_video(session: Session, video: Video, embedder: Embedder) -> int | None:
    """Rebuild a video's chunks. Returns the count, or None if already current.

    The caller commits, so a video is never left half indexed.
    """
    key = f"{video.content_hash}|{CHUNKER_VERSION}|{embedder.name}"
    index_hash = hashlib.sha256(key.encode()).hexdigest()
    if video.index_hash == index_hash:
        return None

    rows = session.scalars(
        select(TranscriptSegment)
        .where(TranscriptSegment.video_id == video.id)
        .order_by(TranscriptSegment.seq)
    )
    chunks = chunk_segments([Segment(r.start_sec, r.end_sec, r.text) for r in rows])
    texts = [c.text for c in chunks]
    if cut := embedder.too_long(texts):
        raise ValueError(f"{cut} chunks are too long for {embedder.name}")
    vectors = embedder.embed_documents(texts)
    if any(len(v) != EMBEDDING_DIM for v in vectors):
        raise ValueError(f"{embedder.name} does not produce {EMBEDDING_DIM} numbers")

    session.execute(delete(Chunk).where(Chunk.video_id == video.id))
    session.add_all(
        Chunk(
            video_id=video.id,
            seq=seq,
            start_sec=chunk.start_sec,
            end_sec=chunk.end_sec,
            text=chunk.text,
            embedding=vector,
        )
        for seq, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True))
    )
    video.index_hash = index_hash
    session.flush()
    return len(chunks)
