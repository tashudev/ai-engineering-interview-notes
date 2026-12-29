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

<!-- expanded-field-notes:start -->

## Expanded handwritten study chapters

Use each chapter as a learning progression: plain-language mental model, concept, example, spoken answer, optional advanced follow-up, and a practical task. Worked examples are illustrative unless a reproducible project is explicitly linked.

### Chapter 1: Data contracts: reliable inputs first

**Mental model:** A data contract is an agreement about what columns, types and values should mean before records enter a system.

**Sketch:** Raw records → Validate → Clean / quarantine → Version. Reject or quarantine unexpected records; explain missing and duplicate handling.

#### Data validation

Define schema (columns, types, required values), ranges and allowed categories. A contract catches renamed fields, missing values, invalid formats and duplicate identities before model use. Avoid silently coercing every error.

#### Data engineering decisions

Version sources and transformations. Preserve raw lineage where appropriate, track rejected records and deterministic replay. For joins, define keys and one-to-many policy to avoid creating duplicate observations. Include privacy and retention constraints.

#### Schema drift

A source may change a column or unit; distribution drift may occur without schema change. Check type/range and unique constraints, then compare feature distribution and operational metrics after release.

**Worked example:**
- Toy feed: quantity expected integer ≥0; records [2, null, -1].
- Accept 2; flag null and -1 with explicit reasons (policy may impute missing only when justified). Track duplicate IDs.

**Mock interview question:** How do you prevent bad data reaching your model?

**30-second answer:** I define a **data contract** with types, ranges, required fields and identity rules, then validate and quarantine invalid rows with reasons. I'd version source and transforms, test failing examples, and monitor schema and distribution changes.

**Optional advanced follow-up:** Validation counts aren't model quality. Report accepted/rejected rates and downstream labels separately.

**Try this:** Write a small schema validator; test renamed, missing, duplicate and out-of-range records; make a validation report.

**Read next:**
- [HF Datasets](https://huggingface.co/docs/datasets/) — Dataset loading, processing, splitting and provenance tools.

### Chapter 2: Split data before fitting anything

**Mental model:** Leakage means the model learns from information it would not actually know when making a real prediction.

**Sketch:** Earlier train → Later validation → Untouched test. Time or entity/group boundaries prevent future information or near duplicates crossing splits.

**Memory hook:** Memory hook: draw a vertical prediction-time line. Anything arriving after that line can't be a feature.

#### Temporal and entity split

For prediction over time, train on earlier records and test later ones. For customers or devices, group by entity when reuse would make evaluation unrealistic. Avoid near duplicates crossing split. State what is allowed at prediction time.

#### Feature pipeline

A feature is a model input. Persist definitions and fitted preprocessing (scaler, tokenization, categories, missing values). Fit on training only, then transform validation/test. Online serving must use the same definitions and shape/types.

#### Training and validation

Start with baseline, define loss, regularization and hyperparameters; use development data to choose. Evaluate untouched holdout once fixed. Record code, model revision, data/time split, seed and uncertainty.

**Worked example:**
- Delayed shipment risk: decision must happen before dispatch.
- Do not use actual delivery outcome, final delay reason or fields created after dispatch. Use a time-based holdout and compare shipping-mode baseline.

**Mock interview question:** Why can random train-test splits overestimate performance?

**30-second answer:** They can mix the same customer, near-duplicate record or future information across train and test. I would use **time or group splitting** when the deployment needs it, fit preprocessing only on train, record the prediction-time contract, and keep the final holdout untouched.

**Optional advanced follow-up:** Train/serve skew can occur even when the split is correct if online encoding or missing-value handling differs.

**Try this:** Design time/group split and leakage audit. Version feature definitions and compare a simple baseline with held-out data.

**Read next:**
- [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) — How leakage and preprocessing can invalidate evaluation.

### Chapter 3: Metrics: count mistakes by their cost

**Mental model:** No single score tells the whole story. Precision asks how many predicted positives were right; recall asks how many actual positives you caught.

**Sketch:** Pred + → Pred − → Actual + → Actual −. Illustrative confusion matrix: true positives 8, false negatives 2, false positives 4, true negatives 86.

#### Confusion matrix

TP = actual positive predicted positive, FP = actual negative predicted positive; FN = missed positive; TN = correctly rejected negative. Accuracy=(TP+TN)/N. Precision=TP/(TP+FP). Recall=TP/(TP+FN).

#### Other metrics

F1 is harmonic mean of precision and recall; PR-AUC summarizes precision-recall trade-off across thresholds. Calibration asks whether predicted probabilities agree with observed frequency. Use error slices by class, time or subgroup and report sample counts.

#### Operational thresholds

High recall may create extra false positives. Choose threshold with cost and review capacity; report top-k precision/recall when only k items can be reviewed. Metric choices must match the decision and data distribution.

**Worked example:**
- TP=8,FN=2,FP=4,TN=86; accuracy=94%.
- Precision=8/12≈66.7%, recall=8/10=80%, F1≈72.7%. Review 12 predictions to catch 8 true positives.

**Mock interview question:** Why not optimize accuracy for fraud or delayed-shipment risk?

**30-second answer:** Rare events make accuracy misleading. I would examine **precision and recall** at operational thresholds, use PR-AUC and calibration where useful, and compare against a simple baseline under the same split. I'd choose a threshold based on false-positive cost and review capacity.

**Optional advanced follow-up:** Define how to handle zero denominators or no positive cases; don't silently drop difficult slices.

**Try this:** Compute metrics from confusion matrix; change FP=12 and explain reviewer trade-off; inspect rare-class and time slices.

**Read next:**
- [scikit-learn model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html) — Definitions and conventions for classification and ranking metrics.

### Chapter 4: Model lifecycle: version, release, monitor

**Mental model:** MLOps is a repeatable process connecting data, training, evaluation, deployment and feedback, so teams can reproduce a model release.

**Sketch:** Data → Training → Evaluate → Release → Monitor. Every stage has versions and independent evidence. Monitoring feeds back into the next release.

**Memory hook:** A model file alone is not reproducibility. Need tokenizer, config, code, split and versioned evidence.

#### Reproducibility

Pin dataset/split, transforms, model weights, config, tokenizer, code, seed, metrics and environment. Track training baseline, hyperparameters and train/validation curves. A registry records model artifacts and versions; experiment tracking records runs.

#### Safe deployment

Validate artifacts, expected input shape and output schema; canary against baseline with predefined criteria. Roll back app/model revision on measured regression; handle irreversible schema changes separately. Do not assume rollback reverses external effects.

#### Monitoring and drift

Input drift is change in feature distribution; quality degradation is measured drop in outcomes. Monitor both where labels exist; data drift is not proof quality worsened. Detect train/serve skew, sample labels, report performance by time/slice and define alert action.

**Worked example:**
- Hypothetical: average feature value shifts after supplier change, labels delayed.
- Alert on schema/distribution, investigate data and verify performance once labels arrive; don't retrain blindly.

**Mock interview question:** What is drift and what would you do after detecting it?

**30-second answer:** Input drift means the incoming distribution changed; performance degradation means measured quality worsened. I'd inspect schema and **train/serve consistency**, compare labeled quality by slice when available, and only make release or retraining changes with evidence.

**Optional advanced follow-up:** Canary and shadow evaluation must honor privacy, budget and side-effect boundaries; predefined rollback threshold prevents metric cherry-picking.

**Try this:** Make a versioned release checklist and rollback criteria; design distribution + label-based monitoring with alert action.

**Read next:**
- [MLflow documentation](https://mlflow.org/docs/latest/) — Experiment tracking, artifacts and model registry workflow.
- [HF Datasets](https://huggingface.co/docs/datasets/) — Dataset loading, processing, splitting and provenance tools.

### Chapter 5: LLM evaluation: separate model and runtime

**Mental model:** An evaluation is a repeatable test of a specific task under stated conditions. A model can select a good action and still have a runtime failure.

**Sketch:** Decision → Intent check → Execution → Effect check → Report → Evidence. Same captured model decision can be replayed under distinct policies; this isolates runtime effects.

#### Define before testing

Write task, success predicate and dataset provenance. Separate development and final holdout; avoid tuning prompts on final answers. Pin model revision, sampling, environment, exact inputs and token caps. Repeat stochastic runs.

#### Record all outcomes

Report sample count, invalid response, refusals, timeout and failed cases; don't exclude inconvenient failures silently. Capture raw final decisions, not private reasoning. Record privacy/cost limitations and confidence or uncertainty.

#### Runtime evaluation

Distinguish correct tool intent, permitted execution, observed committed effect and final reply. Replay identical captured decisions to compare execution policy. A tiny fixture is not general model ranking, production deployment or real user traffic.

**Worked example:**
- Illustrative 12 predictions: both model configurations correct 9/12 (75%), but error costs differ.
- Choose and justify cost weights before seeing results; compare failure slices. Model correctness alone doesn't guarantee safe execution.

**Mock interview question:** How do you prove an AI agent improved?

**30-second answer:** I'd define the task and success predicate first, freeze a held-out dataset and settings, then compare a baseline under equal conditions. I would report **failures, sample count and uncertainty**, and distinguish model decisions from observed runtime effects. Improvement is limited to that evidence.

**Optional advanced follow-up:** If replaying recorded outputs, call it replay, not a fresh model benchmark. For stochastic outputs, report repeated runs and uncertainty.

**Try this:** Design pinned evaluation fixture and compare baseline/alternative. List model revision, seed, inputs, costs, failures and privacy limits.

**Read next:**
- [Model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html) — Definitions and conventions for classification and ranking metrics.
- [Agent Reliability Arena](https://github.com/tashudev/agent-reliability-arena) — Inspect recorded model decisions and policy replay; avoid treating small fixtures as broad rankings.

### Chapter 6: Mini design: delayed-shipment risk

**Mental model:** A useful prediction answers an operational question. Here: which deliveries should someone review before dispatch, using facts known at that time?

**Sketch:** Pre-dispatch data → Validate + split → Baseline / model → Review queue. Evaluate on future-period holdout; choose review capacity before declaring the threshold.

**Memory hook:** Interview cue: state decision/time first, then data, baseline, score, capacity and mistakes. Don't just say 'I trained XGBoost.'

#### Define the decision

Identify prediction time, target delayed delivery and available features. Do not use final outcome information or after-dispatch events. Compare against a simple shipping-mode baseline; measure improvement under time-based holdout.

#### Translate score to action

If reviewers can inspect only top k orders, rank by risk and report top-k precision and recall under fixed capacity. Calibrate scores if used as probabilities. Explain false positives and false negatives in operational cost.

#### Evidence and release

Document data source/size, leakage audit, splits, model/seed, metrics and uncertainty. Monitor drift and actual label quality; canary if appropriate. This is a proposed study design, not a published result or real-world adoption claim.

**Worked example:**
- Hypothetical review budget: 20 of 100 orders. 16 of selected are actually late.
- Top-20 precision=16/20=80%; if 40 total late, recall=16/40=40%. Model outputs alone don't decide business capacity.

**Mock interview question:** How would you explain this project to an interviewer?

**30-second answer:** I'd predict risk using only pre-dispatch features, split by time, and compare against a simple baseline. I would show **top-k precision and recall** at the actual review budget, inspect drift and leakage, and explain false-positive/negative costs. Any claims would be limited to the measured dataset.

**Optional advanced follow-up:** If business cost weights differ, choose decision thresholds with that cost model and validate them independently.

**Try this:** Write a leakage-safe pipeline plan, confusion matrix, time split, review-capacity threshold and monitoring/rollback checklist.

**Read next:**
- [scikit-learn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) — How leakage and preprocessing can invalidate evaluation.
- [MLflow](https://mlflow.org/docs/latest/) — Experiment tracking, artifacts and model registry workflow.

### Chapter checklist

- Explain each concept in your own words before memorizing technical language.
- Speak the sample answer naturally; change it to match what you actually know and did.
- Complete the practical task and test a failure or edge case.
- Explain which assumptions, environment, data and limits your results have.
- Return to the original notebooks for deeper study; these are supplemental pages, not a replacement.

<!-- expanded-field-notes:end -->

<!-- study-experiments:start -->

## Illustrated study experiments

### A model that cheats by seeing tomorrow

We predict whether tomorrow's delivery will be late.

[Read the related chapter in the 2027 expanded notebook](../notebooks/06-data-and-mlops.pdf#page=5)

**Meaning:** Leakage occurs when training uses information that would not exist at prediction time. An impressive evaluation can be meaningless. Reconstruct the information cutoff, split by time and compare a simple baseline.

**Interview question:** how do you trust a 99% model?

**Practice answer:** I ask **what was known when the prediction was made**. I remove future-derived variables, split by event time, audit preprocessing, and compare against a baseline. I report relevant metrics on an untouched test set.

**Try it:** A feature says delivery duration. If actual duration is recorded after arrival, remove it. A promised delivery window available at dispatch may be valid.

**Deep dive:**
- [scikit-learn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) — avoid leakage.
- [TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) — time-order validation.
