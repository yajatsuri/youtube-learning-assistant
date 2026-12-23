from pathlib import Path

import httpx
import pytest

from app.ingestion.sources.ocw import download_captions, load_manifest
from app.ingestion.srt import CaptionParseError

MANIFEST = Path(__file__).resolve().parents[1] / "corpus" / "mit6006.json"


def test_manifest_has_ten_distinct_lectures() -> None:
    lectures = load_manifest(MANIFEST)
    assert len(lectures) == 10
    assert len({x.youtube_id for x in lectures}) == 10
    assert all(len(x.youtube_id) == 11 for x in lectures)
    for number, lecture in enumerate(lectures, start=1):
        assert lecture.filename.endswith(f"_Lecture_{number}_300k.srt")
        assert lecture.title.startswith(f"Lecture {number}:")


def test_download_saves_once(tmp_path: Path) -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        return httpx.Response(200, text="1\n00:00:00,000 --> 00:00:01,000\nhi\n")

    lectures = load_manifest(MANIFEST)[:1]
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        download_captions(lectures, tmp_path, client)
        download_captions(lectures, tmp_path, client)
    assert len(calls) == 1
    assert (tmp_path / lectures[0].filename).exists()


def test_download_does_not_save_an_error_page(tmp_path: Path) -> None:
    transport = httpx.MockTransport(lambda _: httpx.Response(200, text="<html/>"))
    with httpx.Client(transport=transport) as client, pytest.raises(CaptionParseError):
        download_captions(load_manifest(MANIFEST)[:1], tmp_path, client)
    assert list(tmp_path.iterdir()) == []
