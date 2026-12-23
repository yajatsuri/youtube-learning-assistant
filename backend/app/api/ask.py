from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.llm.client import LLM, GeminiLLM, LLMError
from app.qa.service import AskResult, ask
from app.retrieval.embeddings import Embedder, LocalEmbedder

router = APIRouter()


class AskRequest(BaseModel):
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)
    ]
    video_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{11}$")


@lru_cache
def get_embedder() -> Embedder:
    return LocalEmbedder(settings.embedding_model)


@lru_cache
def get_llm() -> LLM:
    if not settings.google_api_key:
        raise HTTPException(503, "GOOGLE_API_KEY is not set")
    return GeminiLLM(
        settings.google_api_key, settings.llm_model, settings.llm_timeout_sec
    )


@router.post("/ask")
def ask_question(
    request: AskRequest,
    session: Annotated[Session, Depends(get_db)],
    embedder: Annotated[Embedder, Depends(get_embedder)],
    llm: Annotated[LLM, Depends(get_llm)],
) -> AskResult:
    try:
        return ask(
            session,
            embedder,
            llm,
            request.question,
            k=settings.retrieval_k,
            min_score=settings.min_score,
            youtube_id=request.video_id,
        )
    except LLMError as error:
        # The details are in the log table; they are not for the browser.
        raise HTTPException(503, "The answering model is unavailable") from error
