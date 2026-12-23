"""Time the local model against Gemini embeddings on real chunks.

Run from backend/ after scripts.index:  python -m scripts.benchmark_embeddings
It compares speed and size only. It says nothing about retrieval quality.
"""

import argparse
import statistics
import time
from collections.abc import Sequence
from typing import Any

from sqlalchemy import select

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import Chunk
from app.retrieval.embeddings import LocalEmbedder

GEMINI_MODEL = "gemini-embedding-2"
# Paid price per 1M input tokens, read from Google's pricing page in December 2026.
GEMINI_USD_PER_MILLION = 0.20
BATCH = 20
QUERY = "how does a hash table handle collisions"


def report(label: str, seconds: float, count: int, query_times: list[float]) -> None:
    print(
        f"{label}: {count} chunks in {seconds:.1f}s ({count / seconds:.1f}/s), "
        f"one query {statistics.median(query_times) * 1000:.0f} ms (median of 5)"
    )


def bench_local(texts: Sequence[str]) -> LocalEmbedder:
    started = time.perf_counter()
    embedder = LocalEmbedder(settings.embedding_model)
    print(f"local model load: {time.perf_counter() - started:.1f}s")
    started = time.perf_counter()
    embedder.embed_documents(texts)
    seconds = time.perf_counter() - started
    query_times = []
    for _ in range(5):
        started = time.perf_counter()
        embedder.embed_query(QUERY)
        query_times.append(time.perf_counter() - started)
    report(f"local {embedder.name}", seconds, len(texts), query_times)
    return embedder


def bench_gemini(texts: Sequence[str], api_key: str) -> None:
    from google import genai
    from google.genai import types

    client: Any = genai.Client(api_key=api_key)

    def embed(batch: Sequence[str]) -> None:
        # One Content per text: a plain list of strings returns a single vector.
        contents = [types.Content(parts=[types.Part(text=t)]) for t in batch]
        response = client.models.embed_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.EmbedContentConfig(output_dimensionality=768),
        )
        if len(response.embeddings) != len(batch):
            raise RuntimeError("expected one embedding per text")

    started = time.perf_counter()
    for i in range(0, len(texts), BATCH):
        embed([f"title: none | text: {t}" for t in texts[i : i + BATCH]])
    seconds = time.perf_counter() - started
    query_times = []
    for _ in range(5):
        started = time.perf_counter()
        embed([f"task: search result | query: {QUERY}"])
        query_times.append(time.perf_counter() - started)
    report(f"gemini {GEMINI_MODEL}", seconds, len(texts), query_times)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=100, help="chunks to embed")
    args = parser.parse_args()

    with SessionLocal() as session:
        everything = list(session.scalars(select(Chunk.text).order_by(Chunk.id)))
    if not everything:
        raise SystemExit("no chunks; run python -m scripts.index first")
    texts = everything[: args.limit]

    local = bench_local(texts)
    # The local tokenizer only approximates Gemini's token count.
    tokens = sum(local.token_count(t) for t in everything)
    longest = max(local.token_count(t) for t in everything)
    cost = tokens / 1_000_000 * GEMINI_USD_PER_MILLION
    print(f"all {len(everything)} chunks: about {tokens} tokens, longest {longest}")
    print(f"estimated paid Gemini cost to embed them once: ${cost:.3f}")

    if not settings.google_api_key:
        print("gemini: skipped, GOOGLE_API_KEY is not set")
        return
    try:
        bench_gemini(texts, settings.google_api_key)
    except Exception as error:  # a quota or key error should not hide the results
        print(f"gemini: failed: {error}")


if __name__ == "__main__":
    main()
