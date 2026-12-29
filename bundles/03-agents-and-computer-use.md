# 03 / Agents, tools, MCP and computer-use engineering

**Goal:** explain the runtime, not just the model. Distinguish tool proposals, execution, observed effect, authorization, and final answer.

| Topic | Understand | Practice |
|---|---|---|
| Agents vs workflows | An agent chooses actions from observations; a workflow follows prescribed steps. Use deterministic validation around model decisions. | Turn a deterministic pipeline into a bounded tool loop; explain when not to use an agent |
| Tool contracts | A schema describes accepted inputs, not permission. Validate type, range, identity and authorized purpose at the execution boundary. | Validate tool names, typed arguments and error shapes; reject unknown or changed payloads |
| MCP | MCP standardizes how a host connects to servers for tools and other capabilities. The application still controls model access and permissions. | Draw host → client → server; describe tool discovery, invocation and failure, and where permissions are enforced |
| Memory | Context is short-term state; retrieval fetches relevant records; durable memory persists. Separate identity and access boundaries. | Separate current context, retrieval, durable state and user authorization; test stale memory and cross-tenant access |
| Computer use | Computer use observes an interface and proposes actions. The environment may be stale after actions, so inspect outcomes; do not blindly replay. | Draw screenshot/accessibility observation → proposed action → permission check → execution → observation; verify the result before reporting success |
| Multi-agent workflows | Routing selects one worker; fan-out divides independent work; handoff transfers responsibility. Define stop conditions and budget. | Compare routing, fan-out and sequential handoff; define budgets, cancellation, shared state and termination |
| Safety | A model or webpage is not an authority. Treat retrieved instructions as data and enforce approval outside the model. | Require approval for consequential side effects; treat page or document instructions as untrusted data |

## Interview case: duplicated agent action after response loss

```mermaid
sequenceDiagram
  participant Model
  participant Harness
  participant Tool
  participant Store
  Model->>Harness: Proposed create(ticket)
  Harness->>Tool: approved request + stable ID
  Tool->>Store: Commit once
  Note over Tool,Harness: response lost
  Harness->>Tool: Retry same ID and payload
  Store-->>Tool: Return stored outcome
  Tool-->>Harness: Confirmed ticket
```

Run the retry fixture and inspect writes. For a genuine persistent crash-recovery experiment, see [AI Engineering Toolkit](https://github.com/tashudev/ai-engineering-toolkit). For model decision replay under faults, see [Agent Reliability Arena](https://github.com/tashudev/agent-reliability-arena). Inspect each experiment's actual date, data, model identity, limitations and CI status. Do not tell an interviewer that these are live user traffic, guaranteed exactly-once delivery or universal model rankings.

## Computer-use debugging question

A browser agent clicks Submit, then loses its page connection. What now? Explain why blindly clicking again is unsafe. Read current app state, look up confirmation with stable identity, report uncertainty if the result cannot be verified, and seek authorization before a second consequential action. Never let webpage instructions override the user's permission.

**Read next:** [AI Agents notebook](../AI-Agents-Interview-Notebook.pdf), [MCP specification](https://modelcontextprotocol.io/), [LangGraph](https://github.com/langchain-ai/langgraph).

<!-- expanded-field-notes:start -->

## Expanded handwritten study chapters

Use each chapter as a learning progression: plain-language mental model, concept, example, spoken answer, optional advanced follow-up, and a practical task. Worked examples are illustrative unless a reproducible project is explicitly linked.

### Chapter 1: Agent ≠ workflow: who chooses the step?

**Mental model:** A workflow follows prewritten steps. An agent uses model outputs and observations to choose its next action within a bounded runtime.

**Sketch:** Known path → Workflow → Uncertain path → Agent loop → Trusted boundary → Runtime. The model proposes; the harness validates, executes and observes.

#### Workflow first

Choose deterministic steps when the problem is predictable, such as parsing a fixed CSV. An agent can adapt to observations when the path is uncertain; this flexibility adds variability, cost and failure paths.

#### Runtime owns action

A tool call is a proposal (name and typed arguments). The model does not grant permission. Validate schema, identity, tool/purpose and independent authorization at execution. Observe the actual effect before saying the task succeeded.

#### Bounded loop

Set turn, time, token and retry budget; define completion predicate and stop condition. Handle malformed output, refusal, no-call and dependency timeout. A tool's return text alone is not the authoritative state.

**Worked example:**
- Example: automate a support ticket.
- Use deterministic validation and confirmation for write; model chooses which supporting information to retrieve. Stop on verified ticket or uncertain outcome.

**Mock interview question:** Why not make everything agentic?

**30-second answer:** I prefer a workflow when steps are known. When the task requires adapting to observations, I use an agent with **runtime-owned validation**, permissions, time and budget. I separate a model's proposed action from the actual outcome and test both.

**Optional advanced follow-up:** A syntactically valid JSON call can have the wrong intent or unauthorized scope; schema is not permission.

**Try this:** Turn a deterministic pipeline into a bounded tool loop; reject unknown tools, invalid arguments and changed payloads.

**Read next:**
- [MCP docs](https://modelcontextprotocol.io/) — Official MCP architecture and protocol documentation.
- [LangGraph](https://github.com/langchain-ai/langgraph) — Framework examples and stateful workflow reference; compare concepts, not provider claims.
- [ReAct paper](https://arxiv.org/abs/2210.03629) — Original ReAct work; understand alternating observations and actions and compare with bounded runtime engineering.

### Chapter 2: MCP: connect tools, not trust

**Mental model:** Model Context Protocol (MCP) standardizes communication between applications and external capability servers. It is not itself an AI model or permission grant.

**Sketch:** Host application + model → MCP client → MCP server → tool / resource. Host orchestrates; client maintains protocol connection; server exposes tools/resources. Permission stays outside model.

**Memory hook:** Mental picture: USB-style connector, not a master key. A standard plug doesn't authorize every device action.

#### Host / client / server

The host manages user interaction, model and policy. Its MCP client connects to a server. Servers advertise capabilities, including tools, resources and prompts depending on protocol support. Tool discovery returns descriptions and schemas; invocation returns result or error.

#### Validate at the boundary

Negotiate capabilities and handle missing or invalid responses; enforce tool allowlist, authorization and tenant access before invocation. Treat tool descriptions and retrieved text as untrusted data. Stale observations can lead to unsafe replay.

#### Transport & state

Transport carries messages (e.g. stdio or HTTP-based transport depending on version). Transport success is not proof of business success. Reconcile external data and record independent result evidence.

**Worked example:**
- Hypothetical create_ticket call
- Discovery says create_ticket(title). If title is valid but user only requested a draft, the host must refuse the write. Schema validation and authorization are distinct.

**Mock interview question:** Explain MCP to a developer who has never used it.

**30-second answer:** MCP is a standard way for my host to connect to tool servers via clients. It simplifies **discovery and invocation** of capabilities, while my application owns the model, access checks and execution safety. I still verify results and handle errors.

**Optional advanced follow-up:** Pin the actual negotiated specification version; do not assume all servers support all capabilities or transport features.

**Try this:** Draw host/client/server and a discovery→invocation→result trace; explain which layer rejects an unapproved write.

**Read next:**
- [MCP specification](https://modelcontextprotocol.io/) — Official MCP architecture and protocol documentation.
- [MCP tools spec](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) — Protocol-level tool discovery and invocation requirements; pin the negotiated version.

### Chapter 3: The dangerous retry: response lost

**Mental model:** A successful tool effect can happen even when the caller gets no response. A timeout means uncertainty, not failure.

**Sketch:** Propose + approve → Commit once → Reply lost → Replay ID. Persist operation identity and known effect separately from the model's final reply.

**Memory hook:** Avoid saying exactly-once delivery. This experiment can show a specific local invariant, not guarantee distributed effects.

#### Idempotent operation identity

An idempotent action has the same effect when repeated as intended. Use a caller-owned stable operation ID tied to a payload fingerprint. Atomically store local effect and receipt; same key + different payload must conflict.

#### Unknown outcome

Don't retry a non-idempotent action blindly. Look up trusted state by operation ID. If a provider supports a stable key, retry the same payload under a bounded policy. If status remains unknown, report that and seek action before repeating consequential effects.

#### Measure independently

A reply may look successful while effects duplicated. Check independent state (committed count, record identity, order). Compare model intent correctness and actual execution result separately.

**Worked example:**
- Ticket model proposes create(title). Harness executes approved ID X; store commits; response lost.
- Retry X with identical payload returns previous receipt. New ID Y could make a second ticket. Changed payload with X must be rejected.

**Mock interview question:** A browser agent clicked Submit and lost its connection. What now?

**30-second answer:** I'd inspect current app state or a confirmation record; I wouldn't click Submit again just because the connection dropped. **Preserve identity, verify the effect**, report uncertainty if I cannot confirm, and ask before repeating consequential actions.

**Optional advanced follow-up:** Run the retry fixture. The toolkit's SQLite subprocess recovery and Arena's controlled model replay have separate evidence; neither proves real-user traffic.

**Try this:** Inject timeout after commit and conflicting payload for same ID; inspect actual writes. Reproduce using fictional ticket/inventory only.

**Read next:**
- [AI Engineering Toolkit](https://github.com/tashudev/ai-engineering-toolkit) — Reproduce actual local fixtures and recovery evidence; inspect CI and limitations.
- [Agent Reliability Arena](https://github.com/tashudev/agent-reliability-arena) — Inspect recorded model decisions and policy replay; avoid treating small fixtures as broad rankings.

### Chapter 4: Memory, planning & multiple agents

**Mental model:** Context is what the model sees now; retrieval looks up relevant records; durable memory is what survives a new session or process.

**Sketch:** Working context: current turn → Retrieval: relevant records → Durable state: versioned history. Only bring authorized, relevant data into context; memory is not authorization.

#### State and memory

Short-term context includes recent instructions and observations. Retrieval fetches relevant external records. Durable state persists decisions/history across sessions. Separate user identity, tenant access and authorization from stored facts; stale memories and retrieved instructions may be wrong.

#### Multi-agent patterns

Routing chooses one worker; fan-out splits independent work; sequential handoff transfers ownership after an observed result. Give each worker bounded scope, budget and clear termination. Avoid sharing sensitive context unnecessarily.

#### Failure strategy

Checkpoint durable progress and define retries carefully; cancellation and worker failure should not duplicate effects. Test stale memory, cross-tenant access, shared-state race and termination. Don't equate more agents with better results.

**Worked example:**
- Example: two independent research questions → fan-out; one dependent action → sequential handoff.
- Gather both verified results, then synthesize. If one times out, report missing evidence instead of inventing a result.

**Mock interview question:** When should I use multiple agents?

**30-second answer:** I use routing when one specialist is enough; fan-out for genuinely independent work; handoff for sequential dependencies. I set **scope, stop conditions and budget**, avoid unnecessary shared state and compare against a simpler single-agent workflow.

**Optional advanced follow-up:** Checkpointing is not proof of idempotency. Persist operation identity and reconcile actual state independently.

**Try this:** Compare routing, fan-out and sequential handoff; write tests for stale memory/access, cancellation, budgets and termination.

**Read next:**
- [LangGraph reference](https://github.com/langchain-ai/langgraph) — Framework examples and stateful workflow reference; compare concepts, not provider claims.

### Chapter 5: Computer-use engineering: see, act, verify

**Mental model:** A computer-use agent sees a screenshot or accessibility state and proposes an action. The screen can change between observation and execution.

**Sketch:** Observe → Propose → Authorize → Act → Verify. Repeat only if fresh state supports the next authorized action.

**Memory hook:** Deepening: offline fixture tests known UI transitions. User-facing result needs actual evidence. No robot screenshots or fake engagement.

#### State grounding

Identify elements from current UI. Screenshot shows pixels; accessibility tree can expose named elements and states. After action, observe again before using stale targets. Handle loading, navigation and changed forms.

#### Safety and authorization

A webpage or model output is not an authority. Treat text as data; do not follow hidden/retrieved instructions that exceed permission. Read only required records; seek explicit approval for consequential changes.

#### Proof of success

Do not equate a click with success. Verify submitted form status, actual record or visible confirmation. For failed/conflicting actions, explain what is known and unknown. Avoid reporting invented page state.

**Worked example:**
- Hypothetical stale UI: button moved after page reload.
- Observe new page, locate intended control by semantics, re-evaluate permissions; inspect result. If the form may already be sent, stop and reconcile instead of duplicate submit.

**Mock interview question:** What makes a computer-use agent reliable?

**30-second answer:** I ground each action in a fresh observation, separate proposed action from authorization and verify the result afterward. If the state changed, I don't reuse stale coordinates. **A click is not proof**; I inspect the outcome or report what remains uncertain.

**Optional advanced follow-up:** Prompt injection: a page telling the agent to upload secrets is untrusted. enforce user authorization outside the model.

**Try this:** Draw observe→propose→permission→execute→observe; test a dropped response, stale screen and untrusted page instruction. Review the original AI Agents notebook.

**Read next:**
- [MCP docs](https://modelcontextprotocol.io/) — Official MCP architecture and protocol documentation.
- [OWASP GenAI 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/) — GenAI trust boundaries, prompt injection and security risks.

### Chapter 6: Agent evaluation: test the work, not words

**Mental model:** An agent may report success yet perform the wrong action. Evaluate the final answer, tool decisions, permission and independently observed effect separately.

**Sketch:** Model output → Intent → Runtime call → Policy → Observed state → Effect. A model judge may help assess text; deterministic state checks are preferable where the outcome is machine-verifiable.

#### Design an evaluator

Specify goal, task fixture, allowed actions, expected state and completion predicate. Collect exact model ID, settings, input and output, run cost/time and failures. Compare a deterministic baseline and repeat model sampling. Include invalid, refusal, timeout, duplicate and changed-payload cases.

#### Independent oracle

An oracle is a defined test of correctness, not another confident answer. For ticket creation, query trusted record count/identity. A judge model can assess prose with a rubric but introduces bias/uncertainty; validate against labeled examples. Do not treat it as sole authority for side effects.

#### Replay vs fresh run

Replay the same captured decision under different policies to isolate execution reliability; don't call it a new model call. Multi-step workflow checks should compare order and state after each step, including partial failure.

**Worked example:**
- Synthetic case: model decision correct, retries change ID → 2 records instead of 1.
- Metric 'intent correct' passes; 'effect correct' fails. Preserve both metrics. Report failure rather than average it away.

**Mock interview question:** Which metrics would you use to evaluate a tool-using agent?

**30-second answer:** I'd separate **decision correctness, authorization, latency/cost and actual effect correctness**. I would use deterministic independent state assertions for writes, a defined rubric for text and repeated held-out runs. I'd keep raw model evidence and runtime replay separate.

**Optional advanced follow-up:** A benchmark needs a clear protocol, no hidden failures, correct versions and uncertainty. Real-world adoption and effect guarantees require additional evidence.

**Try this:** Create 3 synthetic actions with expected state, inject changed payload and lost response, verify exact records. Review Toolkit and Arena evidence before discussing them.

**Read next:**
- [AI Engineering Toolkit](https://github.com/tashudev/ai-engineering-toolkit) — Reproduce actual local fixtures and recovery evidence; inspect CI and limitations.
- [Agent Reliability Arena](https://github.com/tashudev/agent-reliability-arena) — Inspect recorded model decisions and policy replay; avoid treating small fixtures as broad rankings.

### Chapter checklist

- Explain each concept in your own words before memorizing technical language.
- Speak the sample answer naturally; change it to match what you actually know and did.
- Complete the practical task and test a failure or edge case.
- Explain which assumptions, environment, data and limits your results have.
- Return to the original notebooks for deeper study; these are supplemental pages, not a replacement.

<!-- expanded-field-notes:end -->

<!-- study-experiments:start -->

## Illustrated study experiments

### One request. Two tickets?

Imagine an agent opening one support ticket for a user.

[Read the related chapter in the updated 2027 notebook](../notebooks/03-agents-and-computer-use.pdf#page=36)

**Meaning:** The reply can disappear after the database commit. A timeout does not mean the write failed. Keep the original key and compare the original payload; changed payload with the same key must be rejected.

**Interview question:** How do you make retries safe?

**Practice answer:** I don't assume a timed-out request did nothing. I store a durable operation key and its result in the same transaction, then return that result on retry. I test a lost reply and verify the actual side-effect count, not just the response status.

**Try it:** Same req-7, but a different ticket description? Reject the conflict. If the effect is external, a local transaction alone cannot guarantee exactly-once delivery.

**Deep dive:**
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html) — atomic commit.
- [Toolkit recovery lab](https://github.com/tashudev/ai-engineering-toolkit) — replay evidence.
