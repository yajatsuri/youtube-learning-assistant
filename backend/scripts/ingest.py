"""Download the 6.006 captions and load them into Postgres.

Run from backend/:  python -m scripts.ingest
"""

import logging
import sys
from pathlib import Path

import httpx

from app.core.logging import setup_logging
from app.db.session import SessionLocal
from app.ingestion.pipeline import ingest_video
from app.ingestion.sources.ocw import download_captions, load_manifest
from app.ingestion.srt import parse_srt

BACKEND = Path(__file__).resolve().parents[1]
MANIFEST = BACKEND / "corpus" / "mit6006.json"
CAPTIONS = BACKEND.parent / "data" / "captions"

logger = logging.getLogger("ingest")


def main() -> int:
    setup_logging()
    lectures = load_manifest(MANIFEST)
    with httpx.Client(follow_redirects=True, timeout=60) as client:
        download_captions(lectures, CAPTIONS, client)

    for lecture in lectures:
        raw = (CAPTIONS / lecture.filename).read_text(
            encoding="utf-8-sig", errors="replace"
        )
        segments = parse_srt(raw)
        with SessionLocal.begin() as session:
            result = ingest_video(
                session,
                youtube_id=lecture.youtube_id,
                title=lecture.title,
                source=lecture.source,
                caption_quality=lecture.caption_quality,
                caption_url=lecture.caption_url,
                segments=segments,
            )
        logger.info(
            "%s: %s, %d segments, ends at %.0fs",
            lecture.title,
            result,
            len(segments),
            segments[-1].end_sec,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
