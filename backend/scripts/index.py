"""Chunk and embed every ingested video.

Run from backend/:  python -m scripts.index
"""

import logging
import sys

from sqlalchemy import select

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.session import SessionLocal
from app.models import Video
from app.retrieval.embeddings import LocalEmbedder
from app.retrieval.indexing import index_video

logger = logging.getLogger("index")


def main() -> int:
    setup_logging()
    embedder = LocalEmbedder(settings.embedding_model)
    with SessionLocal() as session:
        video_ids = list(session.scalars(select(Video.id).order_by(Video.id)))
    if not video_ids:
        logger.error("no videos; run python -m scripts.ingest first")
        return 1
    for video_id in video_ids:
        with SessionLocal.begin() as session:
            video = session.get_one(Video, video_id)
            count = index_video(session, video, embedder)
            status = "unchanged" if count is None else f"{count} chunks"
            logger.info("%s: %s", video.title, status)
    return 0


if __name__ == "__main__":
    sys.exit(main())
