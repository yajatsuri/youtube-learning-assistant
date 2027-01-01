import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.llm_service import answer_transcript_question
from app.services.retrieval_service import retrieve_chunks

source = Path(sys.argv[1])
data = json.loads(source.read_text(encoding="utf-8"))
out = source.with_name(f"my_answers_{source.stem}.json")
results = []

for case in data["cases"]:
    passages = retrieve_chunks(case["question"], data["chunks"])
    start = time.perf_counter()
    try:
        answer, error = answer_transcript_question(case["question"], passages), None
    except Exception as e:
        answer, error = None, str(e)
    results.append({
        "question": case["question"],
        "answerable": bool(case["expected_chunk_ids"]),
        "answer": answer,
        "error": error,
        "seconds": round(time.perf_counter() - start, 1),
        "passages": [p["text"] for p in passages],
    })
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(len(results), "ERROR" if error else "ok", case["question"])
    time.sleep(4)

print("saved", out)
