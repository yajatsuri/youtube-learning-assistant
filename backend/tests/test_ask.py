from collections.abc import Sequence

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.ask import get_embedder, get_llm
from app.db.session import get_db
from app.llm.client import LLMError, LLMResult, ModelAnswer
from app.main import app
from app.models import EMBEDDING_DIM, AskLog, Chunk, Video
from app.qa.service import REFUSAL, ask
from app.qa.timestamps import clock


def vector(*values: float) -> list[float]:
    return [*values, *[0.0] * (EMBEDDING_DIM - len(values))]


class FakeEmbedder:
    """Every question points along the first axis."""

    name = "fake"

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return [vector(1.0) for _ in texts]

    def embed_query(self, query: str) -> list[float]:
        return vector(1.0)

    def too_long(self, texts: Sequence[str]) -> int:
        return 0


class FakeLLM:
    name = "fake-llm"

    def __init__(
        self, *, covered: bool = True, sources: Sequence[int] = (1,), fail: bool = False
    ) -> None:
        self.reply = ModelAnswer(
            covered=covered, answer="Use chaining.", sources=list(sources)
        )
        self.fail = fail
        self.prompts: list[str] = []

    def generate(self, system: str, prompt: str) -> LLMResult:
        self.prompts.append(prompt)
        if self.fail:
            raise LLMError("quota exceeded")
        return LLMResult(self.reply, 100, 20)


def add_chunk(session: Session, embedding: list[float]) -> None:
    video = Video(
        youtube_id="abcdefghijk",
        title="Lecture 4: Hashing",
        source="mit_ocw",
        caption_quality="human",
        caption_url="https://example.com/a.srt",
        content_hash="0" * 64,
    )
    session.add(video)
    session.flush()
    session.add(
        Chunk(
            video_id=video.id,
            seq=0,
            start_sec=1859.4,
            end_sec=1934.0,
            text="This is an idea called chaining.",
            embedding=embedding,
        )
    )
    session.flush()


def only_log(session: Session) -> AskLog:
    return session.scalars(select(AskLog)).one()


def run(session: Session, llm: FakeLLM, min_score: float = 0.5) -> tuple[str, str]:
    result = ask(session, FakeEmbedder(), llm, "collisions?", k=5, min_score=min_score)
    return result.outcome, result.answer


def test_answer_cites_timestamp_and_is_logged(session: Session) -> None:
    add_chunk(session, vector(1.0))
    llm = FakeLLM(sources=[1, 1, 7])

    result = ask(session, FakeEmbedder(), llm, "collisions?", k=5, min_score=0.5)

    assert result.outcome == "answered"
    [citation] = result.citations  # the repeat and the made-up 7 are dropped
    assert citation.timestamp == "30:59"
    assert citation.url == "https://youtu.be/abcdefghijk?t=1859"
    assert "chaining" in llm.prompts[0]
    log = only_log(session)
    assert (log.outcome, log.input_tokens, log.output_tokens) == ("answered", 100, 20)
    assert log.retrieved[0]["score"] == 1.0


def test_weak_evidence_refuses_without_calling_llm(session: Session) -> None:
    add_chunk(session, vector(0.0, 1.0))  # at right angles to the question
    llm = FakeLLM()

    assert run(session, llm) == ("refused_weak", REFUSAL)
    assert llm.prompts == []
    assert only_log(session).model is None


@pytest.mark.parametrize(
    "llm", [FakeLLM(covered=False), FakeLLM(sources=[]), FakeLLM(sources=[9])]
)
def test_uncovered_or_uncited_answer_is_refused(session: Session, llm: FakeLLM) -> None:
    add_chunk(session, vector(1.0))

    assert run(session, llm) == ("refused_llm", REFUSAL)


def test_llm_failure_is_logged(session: Session) -> None:
    add_chunk(session, vector(1.0))

    with pytest.raises(LLMError):
        run(session, FakeLLM(fail=True))

    log = only_log(session)
    assert (log.outcome, log.error) == ("error", "quota exceeded")


def test_api(session: Session) -> None:
    add_chunk(session, vector(1.0))
    app.dependency_overrides = {
        get_db: lambda: session,
        get_embedder: FakeEmbedder,
        get_llm: lambda: FakeLLM(),
    }
    try:
        client = TestClient(app)
        ok = client.post("/ask", json={"question": "collisions?"})
        assert ok.status_code == 200
        assert ok.json()["citations"][0]["start_sec"] == 1859
        assert client.post("/ask", json={"question": "   "}).status_code == 422
        app.dependency_overrides[get_llm] = lambda: FakeLLM(fail=True)
        down = client.post("/ask", json={"question": "collisions?"})
        assert down.status_code == 503
        assert "quota" not in down.text
    finally:
        app.dependency_overrides = {}


def test_clock_over_an_hour() -> None:
    assert clock(3725) == "1:02:05"
