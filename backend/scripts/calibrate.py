"""Print the best retrieval score for questions that should and should not pass.

Run from backend/:  python -m scripts.calibrate

These questions are only for choosing MIN_SCORE. Keep them out of the Phase 4
evaluation set, or the evaluation would be measuring what was tuned on it.
"""

from app.core.config import settings
from app.db.session import SessionLocal
from app.retrieval.embeddings import LocalEmbedder
from app.retrieval.search import search

GROUPS = {
    "covered by lectures 1-10": [
        "what is the difference between an array and a linked list",
        "why is appending to a dynamic array fast on average",
        "how fast can you sort using only comparisons",
        "what happens when two keys hash to the same slot",
        "how does an AVL tree stay balanced",
        "how do you delete the smallest item from a heap",
        "how do you find the shortest path in an unweighted graph",
        "how can you detect a cycle in a graph",
    ],
    "close to the course, not in lectures 1-10": [
        "how does Dijkstra's algorithm handle edge weights",
        "what is memoization in dynamic programming",
        "how does the Bellman-Ford algorithm find negative cycles",
    ],
    "unrelated": [
        "what is a good recipe for butter chicken",
        "who won the last cricket world cup",
        "how do I renew my passport",
        "explain how vaccines work",
    ],
}


def main() -> None:
    embedder = LocalEmbedder(settings.embedding_model)
    with SessionLocal() as session:
        for name, questions in GROUPS.items():
            print(f"\n{name}")
            for question in questions:
                hits = search(session, embedder, question, k=1)
                if not hits:
                    raise SystemExit("no chunks; run python -m scripts.index first")
                print(f"  {hits[0].score:.3f}  {question}")
    print(f"\ncurrent MIN_SCORE: {settings.min_score}")


if __name__ == "__main__":
    main()
