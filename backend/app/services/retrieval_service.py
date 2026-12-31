from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding


def make_chunks(segments: list[dict], max_chars: int = 900) -> list[dict]:
    """Group adjacent transcript segments while preserving their time range."""
    chunks = []
    current = []
    char_count = 0

    for segment in segments:
        text = segment["text"].strip()
        if not text:
            continue
        if current and char_count + len(text) > max_chars:
            chunks.append(_build_chunk(current))
            current = []
            char_count = 0
        current.append(segment)
        char_count += len(text)

    if current:
        chunks.append(_build_chunk(current))
    return chunks


def _build_chunk(segments: list[dict]) -> dict:
    first = segments[0]
    last = segments[-1]
    return {
        "text": " ".join(segment["text"].strip() for segment in segments),
        "start_ms": first.get("start_ms"),
        "duration_ms": (
            (last.get("start_ms") or 0)
            + (last.get("duration_ms") or 0)
            - (first.get("start_ms") or 0)
        ),
    }


@lru_cache(maxsize=1)
def _model():
    return TextEmbedding("BAAI/bge-small-en-v1.5")


@lru_cache(maxsize=8)
def _embed_passages(texts: tuple[str, ...]):
    vectors = np.array(list(_model().passage_embed(list(texts))))
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def retrieve_chunks(question: str, chunks: list[dict], limit: int = 5) -> list[dict]:
    """Rank chunks by meaning using local embeddings."""
    if not chunks:
        return []
    query = next(iter(_model().query_embed(question)))
    texts = tuple(chunk["text"] for chunk in chunks)
    scores = _embed_passages(texts) @ (query / np.linalg.norm(query))
    return [chunks[i] for i in np.argsort(scores)[::-1][:limit]]
