import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.transcript_service import get_transcript
from app.services.retrieval_service import make_chunks

chunks = make_chunks(get_transcript(sys.argv[1], with_timestamps=True))
for i, chunk in enumerate(chunks):
    chunk["chunk_id"] = f"c{i}"

out = Path(__file__).with_name(sys.argv[2] if len(sys.argv) > 2 else "my_video_cases.json")
with out.open("x", encoding="utf-8") as f:  # "x" won't overwrite your labels
    json.dump({"chunks": chunks, "cases": []}, f, ensure_ascii=False, indent=2)
print(f"{len(chunks)} chunks saved to {out}")
