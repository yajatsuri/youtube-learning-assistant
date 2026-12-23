"""Retrieve, decide whether to answer, answer with citations, and log it."""

import time
from dataclasses import dataclass
from typing import Literal

from sqlalchemy.orm import Session

from app.llm.client import LLM, LLMError, LLMResult
from app.models import AskLog
from app.qa.prompt import SYSTEM, build_prompt
from app.qa.timestamps import clock, youtube_url
from app.retrieval.embeddings import Embedder
from app.retrieval.search import SearchHit, search

REFUSAL = "Not covered in these lectures"

# answered: grounded answer with citations
# refused_weak: retrieval scores too low, LLM not called
# refused_llm: LLM saw the excerpts and said they do not answer it
Outcome = Literal["answered", "refused_weak", "refused_llm"]


@dataclass(frozen=True)
class Citation:
    n: int  # the excerpt number the answer refers to
    title: str
    video_id: str
    start_sec: int
    end_sec: int
    timestamp: str
    url: str


@dataclass(frozen=True)
class AskResult:
    outcome: Outcome
    answer: str
    citations: list[Citation]


def _citation(n: int, hit: SearchHit) -> Citation:
    return Citation(
        n=n,
        title=hit.title,
        video_id=hit.youtube_id,
        start_sec=int(hit.start_sec),
        end_sec=int(hit.end_sec),
        timestamp=clock(hit.start_sec),
        url=youtube_url(hit.youtube_id, hit.start_sec),
    )


def _interpret(
    generated: LLMResult, hits: list[SearchHit]
) -> tuple[Outcome, str, list[Citation]]:
    reply = generated.answer
    # Drop numbers the model made up, and repeats.
    numbers = [n for n in dict.fromkeys(reply.sources) if 1 <= n <= len(hits)]
    # An answer that cites nothing cannot be checked, so it is not shown.
    if not reply.covered or not reply.answer.strip() or not numbers:
        return "refused_llm", REFUSAL, []
    citations = [_citation(n, hits[n - 1]) for n in numbers]
    return "answered", reply.answer.strip(), citations


def _elapsed_ms(started: float) -> int:
    return round((time.perf_counter() - started) * 1000)


def ask(
    session: Session,
    embedder: Embedder,
    llm: LLM,
    question: str,
    *,
    k: int,
    min_score: float,
    youtube_id: str | None = None,
) -> AskResult:
    """Answer one question. Commits a log row, also when the LLM call fails."""
    started = time.perf_counter()
    hits = search(session, embedder, question, k, youtube_id)
    log = AskLog(
        question=question,
        youtube_id=youtube_id,
        retrieved=[
            {"chunk_id": hit.chunk_id, "score": round(hit.score, 4)} for hit in hits
        ],
        retrieval_ms=_elapsed_ms(started),
    )

    def save(outcome: str) -> None:
        log.outcome = outcome
        log.latency_ms = _elapsed_ms(started)
        session.add(log)
        session.commit()

    if not hits or hits[0].score < min_score:
        log.answer = REFUSAL
        save("refused_weak")
        return AskResult("refused_weak", REFUSAL, [])

    log.model = llm.name
    try:
        generated = llm.generate(SYSTEM, build_prompt(question, hits))
    except LLMError as error:
        log.error = str(error)[:2000]
        save("error")
        raise

    outcome, answer, citations = _interpret(generated, hits)
    log.answer = answer
    log.input_tokens = generated.input_tokens
    log.output_tokens = generated.output_tokens
    save(outcome)
    return AskResult(outcome, answer, citations)
