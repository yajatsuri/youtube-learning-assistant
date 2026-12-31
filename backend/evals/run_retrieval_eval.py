import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.retrieval_service import retrieve_chunks


DATA_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("retrieval_cases.json")

def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    chunks = data["chunks"]
    answerable = [case for case in data["cases"] if case["expected_chunk_ids"]]
    unanswerable = [case for case in data["cases"] if not case["expected_chunk_ids"]]
    hits_at_3 = 0
    hits_at_5 = 0
    reciprocal_ranks = []
    abstained = 0

    for case in data["cases"]:
        results = retrieve_chunks(case["question"], chunks, limit=5)
        returned_ids = [chunk["chunk_id"] for chunk in results]
        expected_ids = set(case["expected_chunk_ids"])
        if expected_ids:
            rank = next(
                (index for index, chunk_id in enumerate(returned_ids, start=1)
                 if chunk_id in expected_ids),
                None,
            )
            hits_at_3 += rank is not None and rank <= 3
            hits_at_5 += rank is not None
            reciprocal_ranks.append(1 / rank if rank else 0)
            result = f"rank={rank or 'miss'}"
        else:
            abstained += not returned_ids
            result = "abstained" if not returned_ids else f"returned={returned_ids}"
        print(f"{result:18} {case['question']}")

    hit_rate = hits_at_3 / len(answerable) if answerable else 0
    mrr = sum(reciprocal_ranks) / len(reciprocal_ranks) if reciprocal_ranks else 0
    abstention_rate = abstained / len(unanswerable) if unanswerable else 0
    print(f"\nRecall@3: {hits_at_3}/{len(answerable)} = {hit_rate:.0%}")
    print(f"Recall@5: {hits_at_5}/{len(answerable)}")
    print(f"MRR: {mrr:.3f}")
    print(f"No-answer abstention: {abstained}/{len(unanswerable)} = {abstention_rate:.0%}")


if __name__ == "__main__":
    main()
