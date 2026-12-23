"""Parse SubRip (.srt) captions. Pure functions: no network, no database."""

import re
from dataclasses import dataclass

_TIMING = re.compile(
    r"^(\d+):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{3})"
)
_TAG = re.compile(r"<[^>\n]+>")


class CaptionParseError(ValueError):
    pass


@dataclass(frozen=True)
class Segment:
    start_sec: float
    end_sec: float
    text: str


def _seconds(hours: str, minutes: str, seconds: str, millis: str) -> float:
    total_ms = (int(hours) * 3600 + int(minutes) * 60 + int(seconds)) * 1000
    return (total_ms + int(millis)) / 1000


def parse_srt(raw: str) -> list[Segment]:
    """Return the cues that have text, in file order.

    Cues are found by their timing line, so missing cue numbers or stray blank
    lines do not break parsing. Empty cues and zero-length cues are dropped.
    """
    lines = raw.lstrip("\ufeff").splitlines()
    timings = [(i, m) for i, line in enumerate(lines) if (m := _TIMING.match(line))]

    segments: list[Segment] = []
    for position, (index, match) in enumerate(timings):
        is_last = position + 1 == len(timings)
        stop = len(lines) if is_last else timings[position + 1][0]
        body = [line.strip() for line in lines[index + 1 : stop]]
        # The line just before the next timing is that cue's number, not text.
        while body and not body[-1]:
            body.pop()
        if not is_last and body and body[-1].isdigit():
            body.pop()

        text = " ".join(_TAG.sub("", " ".join(body)).split())
        groups = match.groups()
        start, end = _seconds(*groups[:4]), _seconds(*groups[4:])
        if text and end > start:
            segments.append(Segment(start, end, text))

    if not segments:
        raise CaptionParseError("no captions found; is this really an SRT file?")
    return segments
