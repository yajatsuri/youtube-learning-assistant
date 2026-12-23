"""Store one video's captions. Safe to run again; callable from a script or a job."""

import hashlib
import json
from dataclasses import asdict
from enum import StrEnum

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.ingestion.srt import Segment
from app.models import TranscriptSegment, Video


class IngestResult(StrEnum):
    CREATED = "created"
    UPDATED = "updated"
    UNCHANGED = "unchanged"


def _fingerprint(segments: list[Segment]) -> str:
    payload = json.dumps([asdict(s) for s in segments], sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def ingest_video(
    session: Session,
    *,
    youtube_id: str,
    title: str,
    source: str,
    caption_quality: str,
    caption_url: str,
    segments: list[Segment],
) -> IngestResult:
    """Insert or update one video. The caller commits, so each video is atomic."""
    content_hash = _fingerprint(segments)
    video = session.scalar(select(Video).where(Video.youtube_id == youtube_id))
    result = IngestResult.UPDATED
    if video is None:
        video = Video(youtube_id=youtube_id)
        session.add(video)
        result = IngestResult.CREATED

    captions_changed = video.content_hash != content_hash
    metadata = {
        "title": title,
        "source": source,
        "caption_quality": caption_quality,
        "caption_url": caption_url,
    }
    metadata_changed = any(getattr(video, k) != v for k, v in metadata.items())
    if not captions_changed and not metadata_changed:
        return IngestResult.UNCHANGED

    for key, value in metadata.items():
        setattr(video, key, value)
    video.content_hash = content_hash
    session.flush()

    if captions_changed:
        session.execute(
            delete(TranscriptSegment).where(TranscriptSegment.video_id == video.id)
        )
        session.add_all(
            TranscriptSegment(video_id=video.id, seq=seq, **asdict(segment))
            for seq, segment in enumerate(segments)
        )
        session.flush()
    return result
