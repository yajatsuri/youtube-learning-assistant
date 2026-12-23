from itertools import pairwise

from app.ingestion.srt import Segment
from app.retrieval.chunking import chunk_segments, clean_text


def cues(count: int, length: float = 4.0) -> list[Segment]:
    return [Segment(i * length, (i + 1) * length, f"w{i}") for i in range(count)]


def test_durations_and_overlap() -> None:
    for count in range(20, 200):
        chunks = chunk_segments(cues(count))
        assert all(c.end_sec - c.start_sec <= 90 for c in chunks)
        assert all(c.end_sec - c.start_sec >= 60 for c in chunks[:-1])
        for before, after in pairwise(chunks):
            assert 0 < before.end_sec - after.start_sec <= 15
            assert after.start_sec > before.start_sec


def test_every_caption_is_in_some_chunk() -> None:
    chunks = chunk_segments(cues(101, 3.0))
    words = {word for c in chunks for word in c.text.split()}
    assert words == {f"w{i}" for i in range(101)}
    assert chunks[-1].end_sec == 303.0


def test_small_remainder_is_absorbed() -> None:
    chunks = chunk_segments(cues(21))
    assert [(c.start_sec, c.end_sec) for c in chunks] == [(0.0, 84.0)]


def test_short_video_and_empty_input() -> None:
    assert len(chunk_segments(cues(3))) == 1
    assert chunk_segments([]) == []


def test_long_silence_does_not_stall() -> None:
    segments = [Segment(0, 5, "a"), Segment(500, 505, "b"), Segment(1000, 1005, "c")]
    assert [c.text for c in chunk_segments(segments)] == ["a", "b", "c"]


def test_clean_text() -> None:
    raw = "JASON KU: What's up? AUDIENCE: [INAUDIBLE] a[i] in BFS: yes"
    assert clean_text(raw) == "What's up? a[i] in BFS: yes"
