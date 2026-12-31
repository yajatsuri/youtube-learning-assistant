# Retrieval evaluation

From the `backend` directory, run:

```bash
python evals/run_retrieval_eval.py
```

The included cases use invented example passages so the evaluation can run
without API keys. They are a smoke check for the keyword ranking code, not
evidence that retrieval works well on a real video. Before putting results in
your portfolio, replace the passages with chunks from one video and label the
expected chunk IDs yourself. Keep questions that should have no answer too.

- **Recall@3**: answerable questions where at least one expected chunk appears
  in the first three results.
- **MRR**: rewards expected chunks appearing near the top of the list.
- **No-answer abstention**: unanswerable questions for which retrieval returns
  no chunk.

These metrics evaluate retrieval only. They do not measure whether Gemini's
answer is correct, grounded, or properly cited.
