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
