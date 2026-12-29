# 04 / System design, LLMOps and production reliability

**Goal:** turn a whiteboard sketch into a defendable design with an SLO, evidence and a failure plan.

| Topic | Understand | Practice |
|---|---|---|
| Capacity | Calculate requests per second from volume and peak factor. Estimate concurrency with arrival rate times mean duration when stable. | 100,000 requests/day ≈ 1.16 average RPS; peak at 10× is ~11.6 RPS. Estimate concurrency with Little's Law under stated assumptions. |
| Serving | Queueing, prefill and decode have different latency profiles. Batching trades individual latency for aggregate throughput. | Explain batching vs latency, provider timeouts, quotas and queues; separate TTFT from full completion latency. |
| Cost | Separate input and output token costs, add retry overhead and account for actual provider usage. Reserve before execution. | Estimate input/output tokens separately using versioned price assumptions; cap retry spend before admission. |
| Reliability | Retry transient failures only when the operation is safe. A timeout may occur after commit. Cap work and avoid retry storms. | Define request IDs, rate limits, bounded retries, exponential backoff and jitter, circuit breakers and degraded mode. |
| Evaluation | A fixture tests known behavior; a holdout estimates generalization. Track errors, invalid output and uncertainty separately. | Build a pinned fixture, deterministic assertions and a shadow/canary evaluation; include negative results and confidence limitations. |
| Observability | Metrics summarize populations; traces connect calls; logs give event detail. Use correlation IDs without leaking prompts or secrets. | Metrics: latency distribution, errors, token use, retry count, queue age; traces: correlation IDs, redaction and dependency failures. |
| Deployment | Canary traffic isolates change. Roll back on measured regressions; irreversible schema changes require an independent migration plan. | Canary → evaluate → promote or roll back; separate schema migration safety from application rollout. |

## Mock design: AI inference gateway

Requirements: route requests to eligible providers, track limits, validate responses, expose costs and avoid cross-tenant leakage.

```mermaid
flowchart TD
  Client --> Auth[Auth + request limits]
  Auth --> Reserve[Reserve tokens / budget]
  Reserve --> Router[Model router]
  Router --> P[Provider/model]
  P --> Validate[Validate response]
  Validate --> Meter[Meter actual usage]
  Meter --> Client
  Router --> F[Bounded fallback if safe]
  F --> Validate
```

Explain admission control with [the lab](../practice/labs.py). It simulates a single budget, not a real provider quota. Improve it with a fake clock, per-user limits, reservation reconciliation and concurrent tests. Test timeout after work is charged, exhausted quota, invalid model response, and fallback storms. Discuss failure when a token estimate is wrong.

**Read next:** [System Design notebook](../System-Design-Interview-Notebook.pdf), [Google SRE](https://sre.google/sre-book/monitoring-distributed-systems/), [OpenTelemetry](https://opentelemetry.io/docs/), [OWASP API Security](https://owasp.org/www-project-api-security/).

<!-- expanded-field-notes:start -->

## Expanded handwritten study chapters

Use each chapter as a learning progression: plain-language mental model, concept, example, spoken answer, optional advanced follow-up, and a practical task. Worked examples are illustrative unless a reproducible project is explicitly linked.

### Chapter 1: Capacity: start with a back-of-envelope

**Mental model:** System design is choosing components for a requirement, then showing they will hold up under expected load and failure.

**Sketch:** 100k/day → 1.16 avg RPS → 11.6 peak RPS → ~23 in flight. Requests per second (RPS) is arrival rate; concurrency is how many are in flight.

#### Clarify the workload

Ask requests/day, peak factor, input/output sizes, latency target, geographic needs, provider limits and acceptable failure. Capacity depends on peak, not daily average. State assumptions visibly; use a simple baseline design.

#### Little's Law

In a stable system, average in-flight work L = arrival rate λ × mean time W. If arrivals are 12 requests/s and mean in-flight duration 2 sec, expect around 24 concurrent requests. Burstiness, tail latency and provider quotas require separate tests.

#### SLO vs SLA

Service-level objective (SLO) is a target such as 99% under 2 s, tied to a service-level indicator (SLI) measured metric. SLA is a contractual agreement. Pick useful error budgets and honest measurement windows.

**Worked example:**
- 100,000 requests/day ÷ 86,400 = 1.16 avg RPS.
- Peak 10× ≈11.6 RPS; at mean 2 s, L≈23.2 concurrent. Do not size blindly to the mean; stress bursts.

**Mock interview question:** How would you estimate capacity for an AI API?

**30-second answer:** I'd clarify traffic, token lengths and SLO first. I compute **average and peak RPS**, estimate concurrency under stated stable assumptions, then load-test bursts, tail latency and provider limits. I'd add capacity based on evidence, not the average alone.

**Optional advanced follow-up:** p95 = 95% of samples at or below that value. Average latency can conceal slow tails.

**Try this:** Estimate tokens and concurrent load for 100k/day, 10× peak; set sample SLO and load-test assumptions.

**Read next:**
- [Google SRE monitoring](https://sre.google/sre-book/monitoring-distributed-systems/) — Four golden monitoring signals, practical alerts and reliability trade-offs.

### Chapter 2: Serve models without overwhelming them

**Mental model:** A model-serving system accepts requests, waits for capacity, processes prompt and output tokens, and returns results under explicit deadlines.

**Sketch:** Arrivals → Bounded queue → Batch/prefill → Decode. Backpressure forces producers to wait or reject instead of growing memory indefinitely.

**Memory hook:** Think restaurant: queue capacity, kitchen capacity, wait time. Adding tables won't help a blocked kitchen.

#### Request lifecycle

Queue delay + prefill + decode contribute to latency. Time to First Token (TTFT) measures time to first output. Tokens/sec measures generation rate; full response latency includes all phases and overhead. Batching can increase throughput while hurting individual latency.

#### Admission control

A bounded queue, concurrency semaphore and per-tenant limit constrain work. Reserve budget/capacity before sending provider requests; reject or defer when exhausted. Manage rate limits, retry-after and overall deadline.

#### Serving modern models

Long context can increase cache memory and latency; quantization trades precision and memory. Route to the cheapest eligible model given pinned constraints rather than random fallback. Separate client cancellation from provider completion; reconcile usage.

**Worked example:**
- 12 RPS × mean 2 s ≈ 24 in-flight; max concurrency 16.
- Without rejection, backlog grows if sustainable throughput < demand. Bound queue and define deadline/retry strategy.

**Mock interview question:** Why does batching improve throughput but possibly hurt latency?

**30-second answer:** It lets hardware process multiple requests together more efficiently. But waiting to form a batch and longer jobs can delay individual requests. I measure **TTFT, full latency and tokens/sec separately**, bound queueing and choose batch policy from target workload.

**Optional advanced follow-up:** An autoscaler reacts with delay. Use queue age, utilization and error rate, not just average request count.

**Try this:** Run admission-control lab. Add fake clock, bounded queue and per-user caps; test exhausted quota and timeout.

**Read next:**
- [HF KV cache](https://huggingface.co/docs/transformers/main/kv_cache) — Cache strategies and memory/context trade-offs.
- [Google SRE monitoring](https://sre.google/sre-book/monitoring-distributed-systems/) — Four golden monitoring signals, practical alerts and reliability trade-offs.

### Chapter 3: Costs, retries & fallback: design a budget

**Mental model:** An AI request costs money and capacity. Estimate separately, reserve conservatively and reconcile actual usage after completion.

**Sketch:** Auth + limits → Reserve → Route → Validate → Meter. Never send unlimited fallback requests; reserve and reconcile each allowed attempt.

#### Cost units

Provider prices input and output tokens separately; include cached/uncached pricing if applicable and retry overhead. Pin model revision and price date; record reported token usage. Do not confuse an illustrative estimate with billed cost.

#### Budget design

Reserve estimated worst-case tokens/spend atomically before admission. Meter actual usage; release unused reservation only when outcome/usage verified. Handle callbacks, reconciliation, exhausted quota, cancellation and repeated IDs.

#### Reliability strategy

Retry only transient and safe errors, bounded by deadline/attempts and budget. Exponential backoff + jitter avoids synchronized retries. Circuit breaker stops hitting a failing dependency; degraded mode provides a safe useful alternative.

**Worked example:**
- Illustrative price: $1/M input, $4/M output; 2,000 input + 500 output.
- Cost≈$0.002 + $0.002 = $0.004 before retry/cache/tax. A 2nd equal attempt doubles it; assumptions not current provider pricing.

**Mock interview question:** How would you stop fallback storms?

**30-second answer:** I bound request budgets, attempts and deadlines. Before fallback I check capacity and whether the original outcome is known. I use **backoff, jitter and a circuit breaker**, reserve the possible spend and reconcile actual usage. Unbounded retry can amplify outages.

**Optional advanced follow-up:** A timeout after provider work may still incur charges. Don't release reservation as if no work occurred until reconciliation.

**Try this:** Use versioned hypothetical input/output price. Simulate wrong estimates, exhausted quota, invalid response, timeout-after-charge and fallback storm.

**Read next:**
- [Google SRE monitoring](https://sre.google/sre-book/monitoring-distributed-systems/) — Four golden monitoring signals, practical alerts and reliability trade-offs.
- [OWASP API Security](https://owasp.org/www-project-api-security/) — API security risks, object-level authorization and resource controls.

### Chapter 4: Reliability: observe failure, don't hide it

**Mental model:** Metrics tell you what happened across many requests; logs record details; traces show one request's path across components.

**Sketch:** Numbers → Metrics → Request path → Traces → Event detail → Logs. Use correlation identifiers; redact prompts, tokens and secrets.

**Memory hook:** Alert should suggest action. 'Errors ↑' without baseline, dependency and user impact is hard to triage.

#### What to measure

Latency distribution, errors, throughput, token use, retry count, queue age, provider status and resource utilization. Separate invalid output, refusal and timeout categories; metrics are summaries, not one root-cause verdict.

#### Observability

OpenTelemetry (OTel) instruments traces, metrics and logs. Trace spans connect request stages and dependency timing; correlation IDs link events without leaking content. Redact PII/secrets and use access controls and retention.

#### Failure plan

Set deadlines, bounded retries and safe idempotent writes; degraded mode or reject overload. Monitor SLO, invalidate bad cache and check actual effect. A fixture tests known behavior; holdout estimates generalization under stated assumptions.

**Worked example:**
- Queue age↑, throughput flat, provider time↑: possible dependency slowdown.
- Check trace spans and utilization; reduce admission, avoid retry storms and measure recovery. Don't just extend timeouts.

**Mock interview question:** What would you monitor on your LLM gateway?

**30-second answer:** I'd track user-facing latency/errors, TTFT, token usage and **queue age**, with traces for request stages and redacted structured logs. I'd distinguish model-quality failures from network and runtime errors, then tie alerts to a concrete response or SLO.

**Optional advanced follow-up:** A p95 latency alarm may miss rare timeout errors; monitor error and saturation signals independently.

**Try this:** Design alert based on error rate, latency and queue age; create pinned fixtures and negative results, include confidence limits.

**Read next:**
- [OpenTelemetry docs](https://opentelemetry.io/docs/) — Traces, metrics, logs and instrumentation.
- [Google SRE monitoring](https://sre.google/sre-book/monitoring-distributed-systems/) — Four golden monitoring signals, practical alerts and reliability trade-offs.

### Chapter 5: Release an AI system without gambling

**Mental model:** A safe release is a measured experiment. Pin what changed, expose a small controlled slice, compare, then promote or roll back.

**Sketch:** Baseline → Canary slice → Promote / rollback. Choose thresholds before the experiment; do not change metrics after seeing outcomes.

#### Release protocol

Pin model, tokenizer, config, code, prompts, fixtures and provider settings. Baseline runs on identical holdout; canary receives small eligible traffic. Shadow runs must not produce external writes or charge surprises. Compare latency, safety, quality and cost.

#### Rollout & rollback

Define failure thresholds and ownership in advance. Canary → evaluate → promote or revert. Rollback of app/model does not automatically reverse external effects or irreversible database migrations; use compatible migration and reconciliation plan.

#### Security and privacy

Authenticate every request; enforce per-tenant limits and isolation. Validate response shape and tool permissions; redaction in logs and traces. Use clear restore and incident procedures rather than claim zero errors.

**Worked example:**
- Hypothetical canary: limit at 5% traffic; compare p95 and invalid replies.
- If predefined error threshold breached, stop canary and revert app/config; verify data effects independently. These numbers are design examples, not real metrics.

**Mock interview question:** How would you deploy a new model revision safely?

**30-second answer:** I'd pin the artifacts and establish a regression baseline. I would canary the new revision on an eligible slice, watch predefined quality, latency and cost metrics, **promote only with evidence** or roll back, and handle schema/data migration separately.

**Optional advanced follow-up:** Shadow testing reads only synthetic or authorized data; don't duplicate side effects, expose tenant data or silently double costs.

**Try this:** Specify baseline SLO, canary criteria, roll-back decision, model-evaluation regression and migration plan.

**Read next:**
- [OpenTelemetry](https://opentelemetry.io/docs/) — Traces, metrics, logs and instrumentation.
- [OWASP API Security](https://owasp.org/www-project-api-security/) — API security risks, object-level authorization and resource controls.

### Chapter 6: Whiteboard case: inference gateway

**Mental model:** A gateway sits between clients and AI providers. It controls who can request, how much they may spend, which provider is eligible and what result is returned.

**Sketch:** Client → Auth → Reserve → Router → Provider → Validate. Meter actual usage and return. Fallback only if safe, budgeted and authorized.

**Memory hook:** Answer in order: requirements, estimate, architecture, failure handling, measurement, limits. Avoid claiming a toy simulation is production.

#### Start with requirements

Route to eligible models, enforce quota and tenant isolation, validate responses, meter cost and avoid leaking data. Ask SLO, token caps, rate and traffic peak, allowed providers, retention and failure behavior.

#### Architecture and evidence

Auth+request limits, reserve budget, route provider, validate response, meter and respond. Stable request IDs, bounded retries, safe fallback, correlation IDs, state reconciliation. Capacity and cost assumptions from previous pages inform admission.

#### Test strategy

Use synthetic fixture for deterministic checks, then separate held-out quality evaluation and safe canary. Test timeout after work is charged, exhausted quota, invalid response, wrong estimates, fallback storm and concurrent reservations.

**Worked example:**
- Admission-control lab: single synthetic budget, not real provider quota.
- Extend with fake clock, per-user limits, concurrency, reserve/reconcile usage and rejection. Test recovery after dependency failure.

**Mock interview question:** Give the end-to-end design in 30 seconds.

**30-second answer:** I would authenticate and rate-limit requests, reserve a conservative budget, route only to eligible providers, validate and meter the response. I enforce **bounded retries and tenant isolation**, measure quality/cost/latency and reconcile uncertain operations. I'd test failures before a canary.

**Optional advanced follow-up:** If the token estimate is wrong, avoid silent overspend: reject if no budget, account for actual use and reconcile after completion.

**Try this:** Draw the gateway; run and extend admission-control fixture; include negative results, load assumptions and rollback.

**Read next:**
- [Google SRE](https://sre.google/sre-book/monitoring-distributed-systems/) — Four golden monitoring signals, practical alerts and reliability trade-offs.
- [OpenTelemetry](https://opentelemetry.io/docs/) — Traces, metrics, logs and instrumentation.
- [OWASP API Security](https://owasp.org/www-project-api-security/) — API security risks, object-level authorization and resource controls.

### Chapter checklist

- Explain each concept in your own words before memorizing technical language.
- Speak the sample answer naturally; change it to match what you actually know and did.
- Complete the practical task and test a failure or edge case.
- Explain which assumptions, environment, data and limits your results have.
- Return to the original notebooks for deeper study; these are supplemental pages, not a replacement.

<!-- expanded-field-notes:end -->

<!-- study-experiments:start -->

## Illustrated study experiments

### Why does a fast model feel slow?

Three requests share a service that can handle two at once.

[Read the related chapter in the updated 2027 notebook](../notebooks/04-system-design-and-production.pdf#page=22)

**Meaning:** Here all three requests take the same service time. C feels twice as slow because queue time counts too. More retries can make that queue worse; measure queue age and latency distribution.

**Interview question:** how would you handle overload?

**Practice answer:** I distinguish waiting time from processing time. I bound concurrency and queue length, use deadlines and **backpressure** when demand exceeds capacity, and test with a slow dependency before adding more hardware.

**Try it:** If service is 1s but arrivals keep exceeding two requests per second, the queue can still grow. Introduce admission control and measure rejected work as well.

**Deep dive:**
- [Google SRE signals](https://sre.google/sre-book/monitoring-distributed-systems/) — queue + latency.
- [Python asyncio queues](https://docs.python.org/3/library/asyncio-queue.html) — bounded queues.
