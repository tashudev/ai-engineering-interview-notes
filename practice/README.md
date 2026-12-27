# Practice lab / self assessment

Python 3.11+; standard library only. No API key, model download or GPU.

From the repository root:

```sh
python -m unittest discover -s practice -v
python -m practice.labs
```

These are executable **reference** solutions over synthetic fixtures; no claim of production traffic. Try each prompt before reading the implementation.

| Challenge | Starter prompt | Success criteria |
|---|---|---|
| Retrieval metrics | Implement precision@k, recall@k, MRR@k and binary nDCG@k with duplicate results handled once. | Correct perfect, duplicate, empty and invalid cases. |
| Reliable action | A ticket creation commits, but the response times out. Retry safely. | One effect; changed payload rejected; exhausted retry still leaves committed state visible. |
| Token admission | Select requests within a fixed total budget. | Reject large requests without spending; subsequent smaller request may still be admitted; no overspend. |

## Interview rubric (self-check, not an employer score)

For each challenge, give yourself 0–2 for (1) problem and constraints, (2) invariant, (3) implementation, (4) tests including failure paths, (5) limits and production trade-offs. A strong answer is not just a green test: explain why it holds and what it cannot prove.

## Extend it

- Retrieval: add graded relevance or test macro-average across queries; document the metric definition.
- Retry: replace the in-memory store with SQLite; persist the stable operation ID and outcome in a transaction; test process recreation and conflicting payloads.
- Admission: add deterministic per-tenant windows with a fake clock, concurrent access and reservation/reconciliation. Compare actual and estimated usage.

Do not run any request against real payment, email or external account systems. Use fictional fixtures.
