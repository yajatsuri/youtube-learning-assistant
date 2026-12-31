from functools import lru_cache

from app.services.transcript_service import (
    extract_video_id,
    get_transcript
)

from app.services.llm_service import (
    generate_notes,
    answer_transcript_question,
)
from app.services.retrieval_service import make_chunks, retrieve_chunks


@lru_cache(maxsize=32)
def _cached_segments(youtube_url: str):
    return get_transcript(youtube_url, with_timestamps=True)


def generate_video_notes(youtube_url: str):
    """
    Workflow

    URL
      ↓
    Video ID
      ↓
    Transcript
      ↓
    LLM
      ↓
    Return Notes
    """

    extract_video_id(youtube_url)

    transcript = get_transcript(
        youtube_url
    )

    notes = generate_notes(
        transcript
    )

    return notes


def answer_video_question(youtube_url: str, question: str):
    extract_video_id(youtube_url)
    segments = _cached_segments(youtube_url)
    chunks = make_chunks(segments)
    sources = retrieve_chunks(question, chunks)
    if sources:
        answer = answer_transcript_question(question, sources)
    else:
        answer = "I couldn't find a relevant passage in this video's transcript."
    return {
        "answer": answer,
        "sources": sources,
    }
