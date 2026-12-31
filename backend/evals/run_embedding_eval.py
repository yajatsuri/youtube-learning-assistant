import numpy as np
from fastembed import TextEmbedding

import run_retrieval_eval as runner

model = TextEmbedding("BAAI/bge-small-en-v1.5")


def retrieve_chunks(question, chunks, limit=5):
    docs = np.array(list(model.passage_embed([c["text"] for c in chunks])))
    query = next(iter(model.query_embed(question)))
    scores = docs @ query / (np.linalg.norm(docs, axis=1) * np.linalg.norm(query))
    return [chunks[i] for i in np.argsort(scores)[::-1][:limit]]


runner.retrieve_chunks = retrieve_chunks
runner.main()
