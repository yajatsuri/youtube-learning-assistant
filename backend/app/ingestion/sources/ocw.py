"""The MIT OCW corpus: a checked-in list of lectures, captions fetched once."""

import json
import logging
from dataclasses import dataclass
from pathlib import Path

import httpx

from app.ingestion.srt import parse_srt

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Lecture:
    youtube_id: str
    title: str
    source: str
    caption_quality: str
    caption_url: str
    filename: str


def load_manifest(path: Path) -> list[Lecture]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        Lecture(
            youtube_id=item["youtube_id"],
            title=item["title"],
            source=data["source"],
            caption_quality=data["caption_quality"],
            caption_url=data["base_url"] + item["file"],
            filename=item["file"],
        )
        for item in data["lectures"]
    ]


def download_captions(
    lectures: list[Lecture], directory: Path, client: httpx.Client
) -> None:
    """Download missing caption files. Files already on disk are left alone."""
    directory.mkdir(parents=True, exist_ok=True)
    for lecture in lectures:
        target = directory / lecture.filename
        if target.exists():
            logger.info("already downloaded: %s", lecture.filename)
            continue
        response = client.get(lecture.caption_url)
        response.raise_for_status()
        # Reject an error page served with status 200 before saving it.
        parse_srt(response.content.decode("utf-8-sig", errors="replace"))
        partial = target.with_suffix(".part")
        partial.write_bytes(response.content)
        partial.replace(target)
        logger.info("downloaded: %s", lecture.filename)
