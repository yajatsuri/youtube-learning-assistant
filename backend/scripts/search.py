"""Try the retriever from the terminal.

Run from backend/:  python -m scripts.search "how does chaining work"
"""

import argparse

from app.core.config import settings
from app.db.session import SessionLocal
from app.retrieval.embeddings import LocalEmbedder
from app.retrieval.search import search


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--video", help="YouTube ID to search within")
    args = parser.parse_args()

    embedder = LocalEmbedder(settings.embedding_model)
    with SessionLocal() as session:
        hits = search(session, embedder, args.query, args.k, args.video)
    for hit in hits:
        second = int(hit.start_sec)
        print(f"\n{hit.score:.3f}  {hit.title}  {second // 60}:{second % 60:02d}")
        print(f"       https://youtu.be/{hit.youtube_id}?t={second}")
        print(f"       {hit.text[:200]}...")


if __name__ == "__main__":
    main()
