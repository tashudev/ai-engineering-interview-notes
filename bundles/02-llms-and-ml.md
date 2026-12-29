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

<!-- expanded-field-notes:start -->

## Expanded handwritten study chapters

Use each chapter as a learning progression: plain-language mental model, concept, example, spoken answer, optional advanced follow-up, and a practical task. Worked examples are illustrative unless a reproducible project is explicitly linked.

### Chapter 1: Machine learning: from examples to rules

**Mental model:** A model learns patterns from examples, instead of a person hand-writing every rule. Training chooses its adjustable numbers (parameters).

**Sketch:** Train: learn → Validation: choose → Test: final check. Split by entity or time before learning transforms; do not tune on the final test set.

#### What a model learns

Features are the inputs; a label is the target. A loss measures prediction error, and training adjusts weights to reduce that loss. Generalization means performing well on unseen examples, not memorizing training rows.

#### Leakage and splits

Training learns; validation picks settings; final test estimates held-out quality. A future value or a duplicate customer across splits can leak the answer. Fit scalers/encoders on training only. Class imbalance can make a majority prediction look good.

#### Baseline before complexity

Compare a simple majority/logistic baseline to a more complex model using the same split, metric and evaluation procedure. Regularization discourages overfitting; more parameters are not automatically better.

**Worked example:**
- Toy: 90 normal, 10 fraud; always predict normal.
- Accuracy = 90/100 = 90%, but fraud recall = 0/10 = 0. Choose metrics based on operational cost.

**Mock interview question:** My model scored 99%. Is it good?

**30-second answer:** I'd first ask how the data was split, whether features leak the outcome, and how the model compares with a **simple baseline**. Then I inspect class-specific errors and untouched test data. A high training or aggregate accuracy does not prove useful generalization.

**Optional advanced follow-up:** For rare positives, inspect precision/recall, PR-AUC and thresholds; calibration is how probability predictions match observed frequency.

**Try this:** Split by time/customer; fit preprocessing on train only; compare a majority baseline and report confusion matrix.

**Read next:**
- [scikit-learn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) — How leakage and preprocessing can invalidate evaluation.
- [Model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html) — Definitions and conventions for classification and ranking metrics.

### Chapter 2: Inside a transformer: IDs → next token

**Mental model:** A token is a piece of text represented by an integer ID. An embedding is a learned vector representing a token, not the ID itself.

**Sketch:** Text → IDs → Embedding → Attention → Logits → token. An embedding is a vector; attention mixes contextual information; logits are raw scores.

**Memory hook:** Q = what am I looking for? K = how can I be found? V = what information is returned?

#### Decoder-only model

A tokenizer maps text to IDs. The embedding lookup produces vectors; causal self-attention uses prior context and the current token, not future tokens. Feed-forward layers and normalization further transform representations. The model predicts a distribution for the next token.

#### Attention shape

Given batch B, sequence T and hidden dimension D, input has shape [B,T,D]. Query (Q), key (K), value (V) are learned projections. One head compares each query to keys, scales scores, masks unavailable positions, softmaxes, then combines values.

#### Sampling and logits

Logits are raw scores over the vocabulary before softmax turns them into probabilities. Temperature rescales logits; greedy decoding picks the maximum. Top-p restricts sampling to a probability mass. The output is not a retrieved database record.

**Worked example:**
- Toy softmax: logits [0, ln(3)]
- exp gives [1,3], normalize by 4 → probabilities [0.25,0.75]. One head scores T×T positions before masking.

**Mock interview question:** What does attention do in plain language?

**30-second answer:** Each token computes a query and compares it to keys from the allowed context. Those scores become weights for a combination of value vectors. The result lets the model use relevant earlier tokens. **The causal mask stops seeing future tokens**.

**Optional advanced follow-up:** For one head, QKᵀ has shape [B,T,T]; divide by √d_head, mask, softmax, then multiply V. Heads may share K/V in grouped-query attention.

**Try this:** For B=2, T=4, D=8, h=2, sketch tensor shapes (head size 4); calculate the small softmax and test masked positions.

**Read next:**
- [Hugging Face LLM course](https://huggingface.co/learn/llm-course/) — Beginner-to-practical transformer, tokenizer and model learning exercises.
- [HF cache & attention](https://huggingface.co/docs/transformers/main/cache_explanation) — Concrete explanation of attention key/value cache and token generation.
- [Transformer paper](https://arxiv.org/abs/1706.03762) — Foundational paper: attention and transformer architecture; read the architecture and scaled dot-product attention sections.

### Chapter 3: How an LLM actually answers

**Mental model:** Prefill reads the prompt. Decode produces one new token at a time. KV cache reuses attention calculations rather than memorizing whole answers.

**Sketch:** Prompt IDs → Prefill → Decode token → Append KV. Time to First Token (TTFT) includes time to first output; decode repeats until stop.

**Memory hook:** Think of KV cache as saved earlier attention work. LoRA = a small learned patch. Both have trade-offs, not free quality.

#### Inference clocks

Prefill processes the context; decode repeatedly predicts a token using cached key/value vectors at each layer. KV cache grows with context. Batching can improve throughput but add queue delay. Quantization uses fewer bits for weights, trading memory against possible accuracy/speed changes.

#### Fine-tuning / LoRA

Full fine-tuning can update all model weights; Low-Rank Adaptation (LoRA) freezes base W and learns small matrices B×A (scaled). Train on a defined objective and compare base vs adapter on fixed held-out examples.

#### Measuring honestly

Compare model revision, hardware, batch, input/output token limits and sampling. Time to First Token (TTFT) measures delay to first token; tokens/sec measures generation rate, not total request latency.

**Worked example:**
- 20 output tokens: TTFT 120 ms + 19 × 40 ms = 880 ms; decode ≈25 tok/s.
- W=1024×1024, rank 8 → 8(1024+1024)=16,384 versus 1,048,576 weights (≈1.56%, not total training memory).

**Mock interview question:** Is a fine-tuned model always better?

**30-second answer:** No. I'd compare the base and adapter on the same held-out inputs, record resource limits, inspect the **confusion matrix and failure slices** and test regressions. A better average can hide worse rare-label or safety behavior.

**Optional advanced follow-up:** At rank 16, trainable matrix parameters double to 32,768 for this layer. It's not the total model's training or serving memory.

**Try this:** Measure fixed-revision inference under equal token caps; design base vs adapter evaluation with repeated runs and rare labels.

**Read next:**
- [KV cache](https://huggingface.co/docs/transformers/main/cache_explanation) — Concrete explanation of attention key/value cache and token generation.
- [Quantization](https://huggingface.co/docs/transformers/quantization/overview) — Lower-precision weight storage and method trade-offs.
- [PEFT LoRA](https://huggingface.co/docs/peft/main/conceptual_guides/lora) — LoRA parameters, configuration and practical fine-tuning details.
- [LoRA paper](https://arxiv.org/abs/2106.09685) — Original low-rank adaptation work; read method and parameter-count comparison, not just headline benchmarks.

### Chapter 4: Retrieval: find evidence before answering

**Mental model:** Retrieval-Augmented Generation (RAG) first finds relevant evidence, then gives that evidence to the model to support an answer.

**Sketch:** Question → Hybrid search → Rerank → Top-k docs. Lexical search matches words; dense search compares embedding vectors; rerank scores candidates again.

#### Retrieval pipeline

Chunk versioned documents, attach metadata and access boundaries, create lexical index and/or embeddings. Dense similarity compares vectors; lexical search helps exact names and identifiers. Hybrid search combines candidates; reranking orders them, then choose top-k unique passages.

#### Metrics before claims

Precision@k counts relevant unique hits divided by k (fixed-k convention). Recall@k = found relevant / all relevant. Reciprocal rank = 1/rank first correct item. MRR averages across queries. nDCG compares position-discounted gains to ideal ordering.

#### Duplicate or empty cases

Duplicates should not receive extra relevance credit; document convention for empty ground truth. Measure retrieval separately from answer accuracy. Use labeled queries and error slices rather than generic quality claims.

**Worked example:**
- Ranked [wrong,A,A] at k=3; relevant {A,B}.
- Unique hits=1. Precision=1/3, recall=1/2, reciprocal rank=1/2. Binary nDCG ≈0.387 with duplicate gains zeroed.

**Mock interview question:** Why not just use embeddings for every query?

**30-second answer:** Dense search captures meaning while lexical search helps exact terms. I start with a **deterministic lexical baseline**, compare with dense/hybrid using labeled queries, rerank if useful, and measure citations separately from retrieval. I don't assume embeddings always win.

**Optional advanced follow-up:** If relevance is empty, define whether to skip or score as zero; do not change denominator after seeing results.

**Try this:** Run the retrieval lab. Add duplicate-hit and empty-relevance tests; label a small public dataset; compare lexical vs semantic retrieval.

**Read next:**
- [Model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html) — Definitions and conventions for classification and ranking metrics.
- [HF LLM course](https://huggingface.co/learn/llm-course/) — Beginner-to-practical transformer, tokenizer and model learning exercises.
- [RAG paper](https://arxiv.org/abs/2005.11401) — Original RAG work; understand retrieval plus generation and the provenance motivation.

### Chapter 5: Design a RAG support system

**Mental model:** The goal is a useful, evidence-backed answer, not just a fluent answer. If the evidence is missing, the right answer may be 'I don't know'.

**Sketch:** Auth → Retrieve → Rerank → Ground → Verify. Apply tenant access before retrieval; cite the exact passage or abstain.

**Memory hook:** Checklist: data version; access; retrieval metrics; grounded answer; abstain; cost; failures. Model accuracy and runtime reliability are separate.

#### Requirements first

Use a versioned corpus, authorized tenant retrieval, grounded answer with citations and explicit abstention if no reliable passage. Track stale indexes and missing docs; a RAG system can still hallucinate.

#### Evaluation design

Freeze corpus/index version, exact inputs, model revision, sampling settings and hardware. Use a development split for tuning and untouched holdout. Record sample count, invalid outputs, refusals, timeouts and uncertainty. Compare baselines, inspect unsupported claims and stale data.

#### Operational trade-offs

Choose top-k vs context length; rerank costs latency. Version chunks, index and metadata. Monitor retrieval hit rate and citation correctness separately; protect sensitive documents at ingestion, query and output boundaries.

**Worked example:**
- Hypothetical support case: policy paper updated yesterday.
- A stale indexed passage contradicts newer policy. Evaluate stale-index cases; refresh versioned index, cite source revision and abstain on conflict.

**Mock interview question:** Give your 30-second RAG design answer.

**30-second answer:** I would clarify the corpus and permissions, compare a **lexical baseline** to hybrid retrieval, rerank, then generate only from evidence. I'd measure retrieval and answer correctness separately, include unsupported-citation tests and abstention, and report exactly what the evaluation covers.

**Optional advanced follow-up:** If a customer asks for another tenant's records, query filters alone may not protect leakage; enforce authorization at retrieval and output boundaries.

**Try this:** Build lexical retrieval and rerank fixture, run duplicate metrics; compare base/adapter with fixed splits and repeat tests. Use original HF notebook for deeper model architecture.

**Read next:**
- [HF LLM course](https://huggingface.co/learn/llm-course/) — Beginner-to-practical transformer, tokenizer and model learning exercises.
- [Evaluation metrics](https://scikit-learn.org/stable/modules/model_evaluation.html) — Definitions and conventions for classification and ranking metrics.

### Chapter 6: Model selection: use the right tool

**Mental model:** A model is not just an architecture name. It is weights, tokenizer or processor, configuration, runtime and an evaluated task fit.

**Sketch:** Text generation → Decoder-only → Retrieval → Encoder embeddings → Vision + language → Multimodal model. Architecture determines the kind of input/output; evaluation determines whether it's suitable.

#### Common architectures

Decoder-only LLMs predict next text tokens; encoder models produce representations (useful for classification/embedding). Encoder-decoder models transform an input sequence into an output sequence. Multimodal models use processors/encoders for images or audio too; verify supported modalities.

#### Efficient variants

A mixture-of-experts (MoE) routes tokens to selected expert networks; total vs active parameters differ. Distillation trains a smaller model to imitate a teacher under a defined objective. Quantization reduces precision. None guarantees task quality or speed.

#### Deployment fit

Check actual model ID + pinned revision, license, tokenizer, hardware memory (weights, cache, activations), context/token limits and serving backend. Compare a small baseline and stronger model with same tasks; record latency, cost, error slices and environment.

**Worked example:**
- Hypothetical choice: local classification, retrieval or summarization.
- A small encoder may fit classification/retrieval better than a large chat model; compare quality on labeled inputs and serving constraints rather than assume largest wins.

**Mock interview question:** How would you pick a model for a startup?

**30-second answer:** I start with **task and constraints**, not model popularity. I choose a simple baseline and one stronger eligible candidate, check license, context, hardware and runtime, then evaluate both on the same held-out inputs with cost, latency and failure slices.

**Optional advanced follow-up:** Parameter count does not equal exact VRAM. Estimate weights precision, KV cache, batch and runtime overhead; measure actual usage.

**Try this:** Compare 2–3 model cards using exact model revision, architecture, license, hardware, latency and task eval protocol; do not invent a score.

**Read next:**
- [Hugging Face LLM course](https://huggingface.co/learn/llm-course/) — Beginner-to-practical transformer, tokenizer and model learning exercises.
- [Quantization overview](https://huggingface.co/docs/transformers/quantization/overview) — Lower-precision weight storage and method trade-offs.

### Chapter checklist

- Explain each concept in your own words before memorizing technical language.
- Speak the sample answer naturally; change it to match what you actually know and did.
- Complete the practical task and test a failure or edge case.
- Explain which assumptions, environment, data and limits your results have.
- Return to the original notebooks for deeper study; these are supplemental pages, not a replacement.

<!-- expanded-field-notes:end -->

<!-- study-experiments:start -->

## Illustrated study experiments

### Can an answer show its evidence?

Question: when does a fictional refund window close?

[Read the related chapter in the updated 2027 notebook](../notebooks/02-llms-and-ml.pdf#page=49)

**Meaning:** Retrieval quality depends on what the search returns, not how fluent the final text is. A duplicate doesn't cover a second relevant document. Here A is found but C is missing.

**Interview question:** what would you evaluate in RAG?

**Practice answer:** I check **retrieval separately from generation**. I measure whether relevant sources are found, then verify the answer against those sources. I report rank, duplicate handling and citation correctness, and test missing or conflicting documents.

**Try it:** If order is [C, A, B], precision is 2/3, recall is 2/2, reciprocal rank is 1. What if C contradicts A? Inspect applicability, not just rank.

**Deep dive:**
- [Ranking metrics](https://scikit-learn.org/stable/modules/model_evaluation.html) — metric definitions.
- [RAG paper](https://arxiv.org/abs/2005.11401) — retrieval + generation.
