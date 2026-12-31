from pydantic import BaseModel


class VideoRequest(BaseModel):
    youtube_url: str


class AskRequest(BaseModel):
    youtube_url: str
    question: str


class TranscriptSource(BaseModel):
    start_ms: int | None
    duration_ms: int | None
    text: str


class AskResponse(BaseModel):
    answer: str
    sources: list[TranscriptSource]
