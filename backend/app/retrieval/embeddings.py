"""Turn text into vectors. Everything else depends only on the Embedder protocol."""

from collections.abc import Sequence
from typing import Any, Protocol

# bge models are trained to see this before a search query, not before documents.
BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


class Embedder(Protocol):
    name: str

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]: ...

    def embed_query(self, query: str) -> list[float]: ...

    def too_long(self, texts: Sequence[str]) -> int:
        """How many texts the model would silently cut off."""
        ...


class LocalEmbedder:
    """A sentence-transformers model running on this machine."""

    def __init__(self, model_name: str) -> None:
        # Imported here because it loads PyTorch, which is slow and optional.
        from sentence_transformers import SentenceTransformer

        self.name = model_name
        self._model: Any = SentenceTransformer(model_name)
        self._prefix = BGE_QUERY_PREFIX if "bge-" in model_name else ""

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        vectors = self._model.encode(list(texts), normalize_embeddings=True)
        return [[float(x) for x in row] for row in vectors]

    def embed_query(self, query: str) -> list[float]:
        return self.embed_documents([self._prefix + query])[0]

    def token_count(self, text: str) -> int:
        return len(self._model.tokenizer(text, truncation=False)["input_ids"])

    def too_long(self, texts: Sequence[str]) -> int:
        limit = int(self._model.max_seq_length)
        return sum(self.token_count(t) > limit for t in texts)
