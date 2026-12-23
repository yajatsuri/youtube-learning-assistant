"""Try the retriever from the terminal.

Run from backend/:  python -m scripts.search "how does chaining work"
"""

import argparse

from app.core.config import settings
from app.db.session import SessionLocal
from app.qa.timestamps import clock, youtube_url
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
        print(f"\n{hit.score:.3f}  {hit.title}  {clock(hit.start_sec)}")
        print(f"       {youtube_url(hit.youtube_id, hit.start_sec)}")
        print(f"       {hit.text[:200]}...")


if __name__ == "__main__":
    main()
