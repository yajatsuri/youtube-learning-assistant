from app.services.transcript_service import (
    extract_video_id,
    get_transcript
)

from app.services.llm_service import (
    generate_notes
)


def generate_video_notes(youtube_url: str):
    """
    Workflow

    URL
      ↓
    Video ID
      ↓
    Transcript
      ↓
    Gemini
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
