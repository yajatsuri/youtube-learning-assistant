import math
import re
from collections import Counter

import run_retrieval_eval as runner


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve_chunks(question, chunks, limit=5, k1=1.5, b=0.75):
    docs = [Counter(tokens(c["text"])) for c in chunks]
    lengths = [sum(d.values()) for d in docs]
    average = sum(lengths) / len(docs)
    scores = [0.0] * len(docs)
    for word in set(tokens(question)):
        df = sum(word in d for d in docs)
        if not df:
            continue
        idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, doc in enumerate(docs):
            tf = doc[word]
            scores[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * lengths[i] / average))
    ranked = sorted(range(len(docs)), key=lambda i: scores[i], reverse=True)
    return [chunks[i] for i in ranked[:limit] if scores[i] > 0]


runner.retrieve_chunks = retrieve_chunks
runner.main()
