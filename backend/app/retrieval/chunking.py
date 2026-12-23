"""Group caption segments into overlapping time windows. Pure functions."""

import re
from collections.abc import Sequence
from dataclasses import dataclass

from app.ingestion.srt import Segment

# Bump when the rules below change, so existing chunks get rebuilt.
CHUNKER_VERSION = 1

MIN_SEC = 60.0
TARGET_SEC = 75.0
MAX_SEC = 90.0
OVERLAP_SEC = 15.0

_SPEAKER = re.compile(r"\b(?:AUDIENCE|[A-Z]{3,} [A-Z]{2,}):\s*")
_SOUND_TAG = re.compile(r"\[[A-Z ]+\?*\]")


@dataclass(frozen=True)
class TextChunk:
    start_sec: float
    end_sec: float
    text: str


def clean_text(text: str) -> str:
    """Remove speaker labels and tags such as [INAUDIBLE]."""
    return " ".join(_SOUND_TAG.sub(" ", _SPEAKER.sub(" ", text)).split())


def chunk_segments(segments: Sequence[Segment]) -> list[TextChunk]:
    """Build chunks of 60-90 s that overlap by up to 15 s.

    Chunks begin and end on caption boundaries, so no sentence fragment is cut
    mid-cue and the start time is one a citation can link to. The last chunk of
    a video can be shorter than 60 s; stretching it would break the overlap limit.
    A long silence or a very short video can also give a short chunk.
    """
    kept = [
        Segment(s.start_sec, s.end_sec, text)
        for s in segments
        if (text := clean_text(s.text))
    ]
    chunks: list[TextChunk] = []
    first = 0
    while first < len(kept):
        start = kept[first].start_sec
        last = first
        while (
            last + 1 < len(kept)
            and kept[last].end_sec - start < TARGET_SEC
            and kept[last + 1].end_sec - start <= MAX_SEC
        ):
            last += 1
        is_final = last == len(kept) - 1
        end = kept[last].end_sec
        chunks.append(
            TextChunk(
                kept[first].start_sec,
                end,
                " ".join(s.text for s in kept[first : last + 1]),
            )
        )
        if is_final:
            break
        # If everything left fits in this chunk's 90 s, absorb it rather than
        # leaving a very short chunk at the end.
        if kept[-1].end_sec - start <= MAX_SEC:
            text = " ".join(s.text for s in kept[first:])
            chunks[-1] = TextChunk(start, kept[-1].end_sec, text)
            break
        following = first + 1
        while following <= last and kept[following].start_sec < end - OVERLAP_SEC:
            following += 1
        first = following
    return chunks
