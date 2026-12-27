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
