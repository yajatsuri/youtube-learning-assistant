import re
import subprocess
import sys

names = ["video", "deadlift", "v3", "v4", "v5", "v6", "v7"]
for label, script in [("BM25", "run_keyword_eval.py"), ("Embeddings", "run_embedding_eval.py")]:
    ranks = []
    for name in names:
        out = subprocess.run([sys.executable, f"evals/{script}", f"evals/my_{name}_cases.json"],
                             capture_output=True, text=True, check=True).stdout
        found = re.findall(r"^rank=(\d+|miss)", out, re.M)
        ranks += [None if r == "miss" else int(r) for r in found]
        print(label, name, "Recall@3:", sum(r != "miss" and int(r) <= 3 for r in found), "/", len(found))
    total = len(ranks)
    print(f"== {label}: Recall@3 {sum(bool(r) and r <= 3 for r in ranks)}/{total}, "
          f"Recall@5 {sum(bool(r) for r in ranks)}/{total}, "
          f"MRR {sum(1 / r for r in ranks if r) / total:.3f}\n")
