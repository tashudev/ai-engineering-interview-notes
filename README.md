# AI Engineering Interview Notes

**Study → explain → implement → verify.** A practical interview-preparation collection for AI engineers, software engineers and students preparing for 2027 interviews. These are independent educational resources, not a guarantee of interview coverage or a claim of industry adoption.

## Start here

1. Pick the weakest subject in the table below.
2. Read the relevant notebook and the practice bundle.
3. Solve a scenario independently before revealing its rubric.
4. Run the corresponding reference fixture and extend it with a failure test.
5. Explain what the result proves, and what it does not.

[Open the offline interview workbench](interview-workbench.html) (download the HTML and open it in a browser; GitHub's source preview is not an interactive website). It includes 36 chapter rehearsals plus the original 12 quick drills, searchable study tracks, a 30-second speaking timer, worked examples and a locally saved three-point self-check (not an automated grade). No server, account or key needed.

## Six subject bundles — 36 new pages (136 pages total)

| Subject | Practice notebook (PDF) | Detailed practice guide | Reference notebook |
|---|---|---|---|
| Computer science & systems | [6-page field notebook](notebooks/01-cs-fundamentals.pdf) | [OS, networking, databases, concurrency](bundles/01-cs-fundamentals.md) | System Design |
| Models, LLMs & retrieval | [6-page field notebook](notebooks/02-llms-and-ml.pdf) | [Training, transformers, serving, RAG, eval](bundles/02-llms-and-ml.md) | Hugging Face |
| Agents, MCP & computer use | [6-page field notebook](notebooks/03-agents-and-computer-use.pdf) | [Tool contracts, memory, approval, browser recovery](bundles/03-agents-and-computer-use.md) | AI Agents |
| System design & AI production | [6-page field notebook](notebooks/04-system-design-and-production.pdf) | [Capacity, reliability, cost, observability](bundles/04-system-design-and-production.md) | System Design |
| Coding & debugging | [6-page field notebook](notebooks/05-coding-and-debugging.pdf) | [DSA practice, failures, interview drills](bundles/05-coding-and-debugging.md) | System Design |
| Data engineering & MLOps | [6-page field notebook](notebooks/06-data-and-mlops.pdf) | [Leakage, baselines, deployment, evaluation](bundles/06-data-and-mlops.md) | Hugging Face |

Each new handwritten chapter starts with a plain-language mental model, then an open diagram, precise explanation, concrete worked example, natural first-person interview response, optional advanced follow-up and independent exercise. The paired Markdown guide preserves the earlier material and extends each chapter with source-specific study directions. Read a chapter, speak the answer aloud, then build or test the example.

## Original illustrated notebooks — all 100 pages retained

| Notebook | Pages | What you'll learn |
|---|---:|---|
| [Hugging Face & LLMs](Hugging-Face-Interview-Notebook.pdf) | 25 | Transformers, tokenization, inference, fine-tuning, PEFT, metrics, RAG, GPU training and model serving |
| [AI Agents](AI-Agents-Interview-Notebook.pdf) | 25 | Model and harness, tool calls, memory, LangChain, LangGraph, MCP, multi-agent patterns, evaluation and NVIDIA NOCA |
| [System Design](System-Design-Interview-Notebook.pdf) | 50 | Scaling, consistency, storage, queues, security, observability, startup architecture, industry case studies and AI-system design |

## Four-week roadmap (adjust to your interview date)

| Week | Read | Build and rehearse |
|---|---|---|
| 1 | CS fundamentals, coding | Three DSA tasks, SQLite transactions, HTTP request path |
| 2 | ML, LLMs, data | Retrieval metrics lab; explain leakage, attention shapes, evaluation |
| 3 | Agents and tools | Retry lab; draw tool-call boundaries and recovery; simulate a lost response |
| 4 | Production systems | Admission lab; design a gateway; 45-minute mock coding plus 45-minute design |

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

Supplemental PDF and expanded-guide build: optional ReportLab; run `python scripts/build_notebooks.py`. The structured source is `scripts/field_notes.json`; the embedded Caveat fonts are distributed with their SIL Open Font License in `assets/fonts/`. The original PDFs are unmodified. Provider-specific examples can change. Pin tool and model revisions when reproducing them. Industry diagrams are illustrative unless explicitly supported by an upstream reference. Please propose source-backed corrections, new exercises with expected outputs, or tests that expose a real gap; avoid generic question dumps.
