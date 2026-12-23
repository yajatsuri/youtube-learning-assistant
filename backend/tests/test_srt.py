import pytest

from app.ingestion.srt import CaptionParseError, Segment, parse_srt


def test_parses_times_and_joins_lines() -> None:
    raw = "\ufeff1\r\n00:01:02,500 --> 00:01:05,000\r\nbinary search\r\ntrees\r\n"
    assert parse_srt(raw) == [Segment(62.5, 65.0, "binary search trees")]


def test_drops_empty_and_zero_length_cues_and_tags() -> None:
    raw = (
        "1\n00:00:00,000 --> 00:00:02,000\n\n\n"
        "2\n00:00:02,000 --> 00:00:02,000\nnothing\n\n"
        "3\n01:00:00,000 --> 01:00:01,000\n<i>heap</i>\n"
    )
    assert parse_srt(raw) == [Segment(3600.0, 3601.0, "heap")]


def test_keeps_numbers_that_are_spoken_text() -> None:
    raw = "1\n00:00:00,000 --> 00:00:01,000\n42\n\n2\n00:00:01,000 --> 00:00:02,000\n7\n"
    assert [s.text for s in parse_srt(raw)] == ["42", "7"]


def test_rejects_non_srt_input() -> None:
    with pytest.raises(CaptionParseError):
        parse_srt("<html>Not found</html>")
