# 06 / Data engineering, ML lifecycle and evaluation

**Goal:** show that you understand the entire learning system: data → model → evaluation → deployment → feedback.

| Topic | Understand | Practice |
|---|---|---|
| Data contracts | Contracts define columns/types/ranges and required values. Reject or quarantine bad records rather than silently coerce everything. | How do you detect schema drift? Missing or duplicate rows? / Small input schema, validation report, failing examples |
| Splits and leakage | Split before fitting preprocessors. Temporal/entity grouping prevents future information or near-duplicates leaking across partitions. | Why can random splits overestimate performance? / Time/group split; untouched test set; leakage audit |
| Feature pipeline | Persist feature definitions and training-time transforms. Ensure the online path uses matching encoding and missing-value rules. | How do train and serve match? / Versioned transforms; expected shape and types; missing-value handling |
| Training | Define baseline, train on development data, validate selection, and evaluate untouched holdout once the design is fixed. | What is a baseline, loss and regularization? / Baseline, hyperparameters, seed, train/validation metrics |
| Metrics | Accuracy may hide rare-class errors. Precision measures correct positive predictions; recall measures caught positives. Choose for the operational cost. | When use PR-AUC, F1, calibration or recall? / Class counts and error slices; metric definition; confusion matrix |
| Model release | Pin model weights, config, tokenizer, code and evaluation. Canary against baseline and define rollback thresholds in advance. | What changes when a model revision or tokenizer changes? / Pinned artifacts, evaluation fixture, canary criteria, rollback plan |
| Monitoring | Input drift changes the feature distribution; performance degradation changes measured quality. Monitor both where labels are available. | What is drift vs quality degradation? / Input distribution and label-based quality metrics separately; alert with next action |

## Mini design case: delayed-shipment risk

Goal: flag risky deliveries before dispatch, using only information available before dispatch. Do not use fields that reveal the final outcome. Compare against a simple shipping-mode baseline. Use a time-based holdout, report sample counts, score calibration and top-k recall or precision under the team's review capacity.

A strong interview answer explains leakage, data drift, false positives and the operational decision; not just "I trained XGBoost." This is a proposed study design, not a published benchmark result.

## LLM evaluation protocol

- Define task, success predicate and dataset provenance.
- Split development and final holdout; avoid tuning prompts on final answers.
- Pin model revision, sampling, environment and exact inputs. Repeat stochastic evaluations.
- Report uncertainty, exact sample size, invalid responses, refusals and timeout failures separately.
- Distinguish raw model behavior from tool-runtime safeguards. Evaluate the same decision with separate execution policies when isolating runtime effects.
- Document privacy, cost and reproducibility limitations.

**References:** [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html), [Hugging Face Datasets](https://huggingface.co/docs/datasets/), [MLflow](https://mlflow.org/docs/latest/).
