# AI Engineering Interview Notes

**Study → explain → implement → verify.** Free, open educational interview preparation for AI engineers, software engineers and students preparing for 2027 interviews. Explore 780 pages of illustrated PDF notebooks, practical Python exercises, system design, LLMs and RAG, AI agents and MCP, machine learning, MLOps, databases, networking, operating systems and AI maths. No account or paid API is required for the offline practice fixtures. These are independent resources, not a guarantee of interview coverage or a claim of industry adoption.

Maintained by [Harshit Shah (@tashudev)](https://github.com/tashudev) · [engineering portfolio](https://harshitshah.dev/).

## Start here

1. Pick the weakest subject in the table below.
2. Read the relevant notebook and the practice bundle.
3. Solve a scenario independently before revealing its rubric.
4. Run the corresponding reference fixture and extend it with a failure test.
5. Explain what the result proves, and what it does not.

[Open the offline interview workbench](interview-workbench.html) (download the HTML and open it in a browser; GitHub's source preview is not an interactive website). It includes 36 chapter rehearsals, the original 12 quick drills and 30 illustrated experiment rehearsals (78 total), searchable study tracks, a 30-second speaking timer, worked examples and a locally saved three-point self-check (not an automated grade). No server, account or key needed.

## Eleven subject bundles + one advanced notebook — 680 supplemental pages (780 pages total)

All eleven subject books now use their expanded 2027 editions at the same stable notebook paths. Earlier short editions remain in Git history; public MLOps, database, and inference editions use illustrative cases rather than private project-specific details. If the GitHub preview does not render, click **Download raw file**; the full PDF opens in any PDF reader.

| Subject | Practice notebook (PDF) | Detailed practice guide | Reference notebook |
|---|---|---|---|
| Computer science & systems | [57-page expanded 2027 CS/DSA sketchbook](notebooks/01-cs-fundamentals.pdf) | [OS, networking, databases, concurrency](bundles/01-cs-fundamentals.md) | System Design |
| Models, LLMs & retrieval | [60-page expanded 2027 models, LLMs and retrieval research notebook](notebooks/02-llms-and-ml.pdf) | [Training, transformers, serving, RAG, eval](bundles/02-llms-and-ml.md) | Hugging Face |
| Agents, MCP & computer use | [58-page expanded 2027 agent reliability case notebook](notebooks/03-agents-and-computer-use.pdf) | [Tool contracts, memory, approval, browser recovery](bundles/03-agents-and-computer-use.md) | AI Agents |
| System design & AI production | [63-page expanded 2027 architecture casebook](notebooks/04-system-design-and-production.pdf) | [Capacity, reliability, cost, observability](bundles/04-system-design-and-production.md) | System Design |
| Coding & debugging | [52-page expanded 2027 coding and debugging investigation notebook](notebooks/05-coding-and-debugging.pdf) | [DSA practice, failures, interview drills](bundles/05-coding-and-debugging.md) | System Design |
| Data engineering & MLOps | [55-page expanded 2027 public MLOps notebook](notebooks/06-data-and-mlops.pdf) | [Leakage, baselines, deployment, evaluation](bundles/06-data-and-mlops.md) | Hugging Face |
| Computer architecture & OS | [52-page expanded 2027 illustrated notebook](notebooks/07-computer-architecture-os.pdf) | [Bits, CPU/cache/RAM, scheduling, paging, files](bundles/07-computer-architecture-os.md) | System Design |
| Networks, web & security | [54-page expanded 2027 blue field journal](notebooks/08-networks-web-security.pdf) | [DNS/TCP/TLS/HTTP, transport, sessions, debugging](bundles/08-networks-web-security.md) | System Design |
| Databases & backend | [56-page expanded 2027 public database notebook](notebooks/09-databases-backend.pdf) | [Indexes, joins, ACID, cache, API contracts](bundles/09-databases-backend.md) | System Design |
| Software engineering | [54-page expanded 2027 software field notebook](notebooks/10-software-engineering.pdf) | [Git, regression tests, containers, CI/CD, terminal](bundles/10-software-engineering.md) | System Design |
| AI maths & statistics | [56-page expanded 2027 AI maths deep notebook](notebooks/11-ai-maths-statistics.pdf) | [Vectors, matrices, gradient, Bayes, sampling](bundles/11-ai-maths-statistics.md) | Hugging Face |

The expanded notebooks start from plain-language mental models and add source-linked explanations, diagrams, worked examples, interview practice, and exercises. The paired Markdown guides retain the compact study examples; their PDF links point to related chapters in the current books. Read a chapter, speak the answer aloud, then build or test the example.

## Advanced: LLM inference and AI systems engineering

[63-page 2027 public learning edition](notebooks/21-llm-inference-ai-systems-engineering-2027.pdf) — model-serving mechanics, memory, batching, benchmark interpretation, evaluation and production controls.

## Original illustrated notebooks — all 100 pages retained

| Notebook | Pages | What you'll learn |
|---|---:|---|
| [Hugging Face & LLMs](Hugging-Face-Interview-Notebook.pdf) | 25 | Transformers, tokenization, inference, fine-tuning, PEFT, metrics, RAG, GPU training and model serving |
| [AI Agents](AI-Agents-Interview-Notebook.pdf) | 25 | Model and harness, tool calls, memory, LangChain, LangGraph, MCP, multi-agent patterns, evaluation and NVIDIA NOCA |
| [System Design](System-Design-Interview-Notebook.pdf) | 50 | Scaling, consistency, storage, queues, security, observability, startup architecture, industry case studies and AI-system design |

## Learning path (adjust to your interview date)

**New to computing?** Begin with Computer Architecture & OS, then Networks/Web/Security, Database/Backend and Software Engineering. Follow with CS/DSA and AI Maths, then LLMs, agents, production and MLOps. Start with the corresponding expanded edition. All eleven subject books are now expanded; the three original core notebooks remain unchanged.

| Week | Read | Build and rehearse |
|---|---|---|
| 1 | Architecture/OS, networking, CS fundamentals, coding | Three DSA tasks, SQLite transactions, HTTP request path |
| 2 | AI maths, ML, LLMs, data | Retrieval metrics lab; explain leakage, attention shapes, evaluation |
| 3 | Databases/backend, agents and tools | Retry lab; draw tool-call boundaries and recovery; simulate a lost response |
| 4 | Software engineering, production systems | Admission lab; design a gateway; 45-minute mock coding plus 45-minute design |

## Runnable practice (no API key)

Python 3.11+; run from the repo root:

```sh
python -m unittest discover -s practice -v
python -m practice.labs
```

Three deterministic reference fixtures: retrieval quality, lost-response retry/idempotency and token-budget admission. [Read exercise prompts, edge cases and extension tasks](practice/README.md). Solutions use fictional data and standard library only; in-memory simulated behavior is not a production guarantee.

## Real engineering case study links

- [AI Engineering Toolkit](https://github.com/tashudev/ai-engineering-toolkit) — reproducible tool-reliability and crash-recovery experiments, with evidence and limitations documented in the repository.
- [Agent Reliability Arena](https://github.com/tashudev/agent-reliability-arena) — examine how model intent is separated from execution policies and side-effect verification. Check the linked evidence and version before citing model results.
- [System Design Primer](https://github.com/donnemartin/system-design-primer) — upstream reference; not authored here.

## Primary references

- [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/)
- [LangChain Agents](https://docs.langchain.com/oss/python/langchain/agents), [LangGraph](https://github.com/langchain-ai/langgraph)
- [Model Context Protocol](https://modelcontextprotocol.io/) and [NVIDIA NOCA](https://github.com/NVIDIA/NOCA)
- [Google SRE](https://sre.google/sre-book/monitoring-distributed-systems/), [OWASP API Security](https://owasp.org/www-project-api-security/)
- [OpenTelemetry](https://opentelemetry.io/docs/), [Python](https://docs.python.org/3/), [SQLite](https://www.sqlite.org/lang_transaction.html)

Historical short-edition builders: the legacy scripts and `scripts/field_notes.json` describe the earlier supplemental notes. Run them only in a disposable checkout if you want to reproduce those historical editions; running them over the current notebook paths would replace the expanded 2027 PDFs. The three original core notebooks are unchanged. The embedded Caveat fonts are distributed with their SIL Open Font License in `assets/fonts/`. Provider-specific examples can change. Pin tool and model revisions when reproducing them. Industry diagrams are illustrative unless explicitly supported by an upstream reference. Please propose source-backed corrections, new exercises with expected outputs, or tests that expose a real gap; avoid generic question dumps.

## Contribute

Found a source-backed correction, a useful exercise, or a reproducible test gap? See [CONTRIBUTING.md](CONTRIBUTING.md) for small starter contributions and exact checks. Open an issue with your specific observation before proposing a larger change.
