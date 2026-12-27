# 02 / Machine learning, LLMs and retrieval

**Goal:** explain a model mathematically enough to diagnose it, and measure a result honestly.

| Area | Understand | Practice |
|---|---|---|
| ML fundamentals | Train/validation/test split, label leakage, class imbalance, generalization | Split data by time or customer; compare majority baseline with held-out results |
| Transformers | Token IDs, embedding dimensions, self-attention, logits, decoding | Calculate softmax and explain attention shapes for batch B, sequence T, hidden size D |
| Inference | Prefill, decode, KV cache, batching, quantization | Compare latency under fixed model revision, input/output token limits and hardware |
| Fine-tuning | Full tuning vs LoRA, training objective, held-out regression | Explain base vs adapter evaluation; inspect confusion matrix, not just average accuracy |
| Retrieval | Embedding similarity, lexical vs dense search, reranking, top-k | Run the retrieval lab; add a duplicate-hit and empty-relevance test |
| Evaluation | Precision/recall, MRR, nDCG, uncertainty, failure slices | Label relevance on a small public dataset before measuring; report sample count |

## Design interview: RAG for product support

**Requirements:** answer from a versioned corpus, cite evidence, abstain if no reliable passage, protect tenant data.

```mermaid
flowchart LR
  Q[Question] --> A[Authorization]
  A --> R[Hybrid retrieval]
  R --> K[Rerank]
  K --> G[Grounded generation]
  G --> V[Citation checks / abstain]
  V --> U[Answer + evidence]
```

**Practice:** start with a deterministic lexical baseline, measure retrieval separately from answer correctness, and evaluate unsupported citations, missing documents and stale indexes. RAG does not eliminate hallucinations. A small fixture cannot establish production accuracy.

**Worked mini-case:** for ranked results wrong, A, A at k=3 with relevant A and B, precision is 1/3, recall 1/2, MRR 1/2; duplicates do not count as extra hits. Run [the lab](../practice/labs.py) to reproduce binary nDCG as well.

**Read next:** [Hugging Face notebook](../Hugging-Face-Interview-Notebook.pdf); [Hugging Face LLM course](https://huggingface.co/learn/llm-course/); [scikit-learn model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html).
