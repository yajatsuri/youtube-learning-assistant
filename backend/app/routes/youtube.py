import traceback

from fastapi import APIRouter, HTTPException

from app.schemas.notes_schema import (
    NotesResponse
)

from app.schemas.video_schema import (
    VideoRequest,
    AskRequest,
    AskResponse,
)

from app.schemas.error_schema import (
    ErrorResponse
)

from app.services.notes_service import (
    generate_video_notes,
    answer_video_question,
)

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
def ask_about_video(request: AskRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    return answer_video_question(request.youtube_url, request.question.strip())


@router.post(
    "/generate-notes",
    response_model=NotesResponse,
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Invalid YouTube URL"
        },
        404: {
            "model": ErrorResponse,
            "description": "Transcript unavailable"
        },
        500: {
            "model": ErrorResponse,
            "description": "LLM generation failed"
        }
    }
)
def generate_notes_route(
    request: VideoRequest,
):
    try:
        return generate_video_notes(
            request.youtube_url
        )

    except Exception as e:
        print("=" * 80)
        print("UNHANDLED EXCEPTION")
        traceback.print_exc()
        print("=" * 80)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
