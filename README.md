# AI Engineering Interview Notes

**Study → explain → implement → verify.** A practical interview-preparation collection for AI engineers, software engineers and students preparing for 2027 interviews. These are independent educational resources, not a guarantee of interview coverage or a claim of industry adoption.

## Start here

1. Pick the weakest subject in the table below.
2. Read the relevant notebook and the practice bundle.
3. Solve a scenario independently before revealing its rubric.
4. Run the corresponding reference fixture and extend it with a failure test.
5. Explain what the result proves, and what it does not.

[Open the offline interview workbench](interview-workbench.html) (download the HTML and open it in a browser; GitHub's source preview is not an interactive website). It includes 36 chapter rehearsals, the original 12 quick drills and 30 illustrated experiment rehearsals (78 total), searchable study tracks, a 30-second speaking timer, worked examples and a locally saved three-point self-check (not an automated grade). No server, account or key needed.

## Eleven subject bundles — 66 supplemental pages (166 pages total)

| Subject | Practice notebook (PDF) | Detailed practice guide | Reference notebook |
|---|---|---|---|
| Computer science & systems | [7-page field notebook](notebooks/01-cs-fundamentals.pdf) | [OS, networking, databases, concurrency](bundles/01-cs-fundamentals.md) | System Design |
| Models, LLMs & retrieval | [7-page field notebook](notebooks/02-llms-and-ml.pdf) | [Training, transformers, serving, RAG, eval](bundles/02-llms-and-ml.md) | Hugging Face |
| Agents, MCP & computer use | [7-page field notebook](notebooks/03-agents-and-computer-use.pdf) | [Tool contracts, memory, approval, browser recovery](bundles/03-agents-and-computer-use.md) | AI Agents |
| System design & AI production | [7-page field notebook](notebooks/04-system-design-and-production.pdf) | [Capacity, reliability, cost, observability](bundles/04-system-design-and-production.md) | System Design |
| Coding & debugging | [7-page field notebook](notebooks/05-coding-and-debugging.pdf) | [DSA practice, failures, interview drills](bundles/05-coding-and-debugging.md) | System Design |
| Data engineering & MLOps | [7-page field notebook](notebooks/06-data-and-mlops.pdf) | [Leakage, baselines, deployment, evaluation](bundles/06-data-and-mlops.md) | Hugging Face |
| Computer architecture & OS | [5 illustrated pages](notebooks/07-computer-architecture-os.pdf) | [Bits, CPU/cache/RAM, scheduling, paging, files](bundles/07-computer-architecture-os.md) | System Design |
| Networks, web & security | [4 illustrated pages](notebooks/08-networks-web-security.pdf) | [DNS/TCP/TLS/HTTP, transport, sessions, debugging](bundles/08-networks-web-security.md) | System Design |
| Databases & backend | [5 illustrated pages](notebooks/09-databases-backend.pdf) | [Indexes, joins, ACID, cache, API contracts](bundles/09-databases-backend.md) | System Design |
| Software engineering | [5 illustrated pages](notebooks/10-software-engineering.pdf) | [Git, regression tests, containers, CI/CD, terminal](bundles/10-software-engineering.md) | System Design |
| AI maths & statistics | [5 illustrated pages](notebooks/11-ai-maths-statistics.pdf) | [Vectors, matrices, gradient, Bayes, sampling](bundles/11-ai-maths-statistics.md) | Hugging Face |

Each new handwritten chapter starts with a plain-language mental model, then an open diagram, precise explanation, concrete worked example, natural first-person interview response, optional advanced follow-up and independent exercise. The paired Markdown guide preserves the earlier material and extends each chapter with source-specific study directions. Read a chapter, speak the answer aloud, then build or test the example.

## Original illustrated notebooks — all 100 pages retained

| Notebook | Pages | What you'll learn |
|---|---:|---|
| [Hugging Face & LLMs](Hugging-Face-Interview-Notebook.pdf) | 25 | Transformers, tokenization, inference, fine-tuning, PEFT, metrics, RAG, GPU training and model serving |
| [AI Agents](AI-Agents-Interview-Notebook.pdf) | 25 | Model and harness, tool calls, memory, LangChain, LangGraph, MCP, multi-agent patterns, evaluation and NVIDIA NOCA |
| [System Design](System-Design-Interview-Notebook.pdf) | 50 | Scaling, consistency, storage, queues, security, observability, startup architecture, industry case studies and AI-system design |

## Learning path (adjust to your interview date)

**New to computing?** Begin with Computer Architecture & OS, then Networks/Web/Security, Database/Backend and Software Engineering. Follow with CS/DSA and AI Maths, then LLMs, agents, production and MLOps. Each existing field notebook ends with a full-page illustrated experiment. New foundation notebooks use the same experiment-led teaching format; the first 136 pages remain unchanged in substance.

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

Supplemental PDF and expanded-guide build: install optional ReportLab and PyMuPDF; run `python scripts/build_notebooks.py` followed by `python scripts/build_study_experiments.py`. The latter appends the 30 illustrated experiments, expands the source guides, and updates the workbench. It is safe to rerun after the base builder. The structured source is `scripts/field_notes.json`; the embedded Caveat fonts are distributed with their SIL Open Font License in `assets/fonts/`. The original PDFs are unmodified. Provider-specific examples can change. Pin tool and model revisions when reproducing them. Industry diagrams are illustrative unless explicitly supported by an upstream reference. Please propose source-backed corrections, new exercises with expected outputs, or tests that expose a real gap; avoid generic question dumps.
