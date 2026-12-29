# 01 / Computer science foundations

**Goal:** explain what happens beneath Python, HTTP and a model-serving system. Start here if an interviewer asks you to implement rather than name a framework.

| Concept | Explain without notes | Practice |
|---|---|---|
| Data structures | Hash table lookup (average O(1), worst case not O(1)), arrays, stacks, queues, heaps | Deduplicate events while preserving order; implement top-k with a heap |
| Algorithms | Big-O, BFS vs DFS, binary search invariant | Write BFS over an adjacency list; test a cycle and an unreachable node |
| Operating systems | Process vs thread, virtual memory, paging, file descriptors, scheduling | Explain why CPU-bound Python threads may not scale; measure I/O vs CPU work separately |
| Networks | DNS, TLS, HTTP status, TCP vs UDP, timeouts | Draw the request path from browser to API; distinguish connection, read and deadline timeouts |
| Databases | Index, transaction, isolation, unique constraints, joins | Use SQLite to demonstrate a uniqueness violation and rollback; explain why read-before-write is unsafe under concurrent writes |
| Concurrency | Race, lock, deadlock, cancellation, backpressure | Build a bounded queue; stop producers gracefully when consumers are unavailable |

## Mock interview

**Prompt:** A web service receives the same message twice after a timeout. Its database shows two rows. How do you fix this?

Start with: timeout does not indicate whether the first transaction committed. Define a stable operation key. Use a unique constraint and persist outcome atomically with the business effect; handle changed payload for the same key; read the previous outcome on a duplicate. Explain crash recovery, concurrent requests, and whether external side effects participate in the transaction.

**Practice:** run the retry lab in [labs.py](../practice/labs.py), then add a persistence test using a temporary SQLite database. Include a concurrent test using separate database connections. Do not claim the in-memory reference is durable.

## Read next

- [System Design notebook](../System-Design-Interview-Notebook.pdf), especially its networking, storage, concurrency and reliability chapters.
- [Python tutorial](https://docs.python.org/3/tutorial/), [SQLite transactions](https://www.sqlite.org/lang_transaction.html), [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP).

<!-- expanded-field-notes:start -->

## Expanded handwritten study chapters

Use each chapter as a learning progression: plain-language mental model, concept, example, spoken answer, optional advanced follow-up, and a practical task. Worked examples are illustrative unless a reproducible project is explicitly linked.

### Chapter 1: Choose the right data structure

**Mental model:** Mental model: a data structure is the way you organize information so the operation you need is cheap.

**Sketch:** Find by key → Hash map → Keep arrival order → Queue → Get largest k → Heap. Choose by access pattern, not by the fanciest name.

#### Arrays & maps

An array keeps values in order; indexing is O(1) but insertion in the middle can shift items. A hash table maps a key to a value: **average O(1)** lookup, worst case not guaranteed. A set tracks unique keys.

#### Stack vs queue

A stack is last-in, first-out (LIFO): useful for nested brackets. A queue is first-in, first-out (FIFO): useful for request workers. A heap keeps its smallest/largest item accessible; push/pop are O(log n).

#### Why Big-O?

Big-O describes growth as input grows, not exact seconds. State assumptions about hash operations and distinguish work from extra memory. A cache stores copies; it is not your source of truth.

**Worked example:**
- Worked: events [A, B, A, C] → [A, B, C]
- Scan once; add only unseen keys to a set and result list. O(n) expected time, O(n) space.

**Mock interview question:** How do you choose a structure in an interview?

**30-second answer:** I start with the operation I need most: **lookup**, order or top-k. For unique events I use a set plus a list; for top-k I might maintain a heap of size k. I explain average and worst-case assumptions, then test duplicates.

**Optional advanced follow-up:** Top-k stream of n items? Maintain a min-heap of k; O(n log k) work, O(k) heap memory.

**Try this:** Build order-preserving deduplication and top-k; test empty input, ties and k > n.

**Read next:**
- [Python data structures](https://docs.python.org/3/tutorial/datastructures.html) — Python list, set and dict examples.
- [Python tutorial](https://docs.python.org/3/tutorial/) — Beginner Python language exercises.

### Chapter 2: Algorithms: follow the invariant

**Mental model:** An algorithm is a step-by-step method. An invariant is something you promise stays true while the steps run.

**Sketch:** A → B → C → D → E. Breadth-first search (BFS): visit layer 0, then layer 1, then layer 2.

**Memory hook:** Invariant = what never becomes false. Before every loop, tell yourself what has already been processed.

#### BFS and DFS

BFS uses a queue and explores neighbors by distance; shortest paths in an unweighted graph. Depth-first search (DFS) uses a stack or recursion and follows one branch first. Both are O(V+E) with adjacency lists and visited sets.

#### Binary search

On a sorted array, maintain the interval that could contain the target. At each step discard only the half that cannot contain it. O(log n) comparisons; test endpoints and empty input.

#### What breaks it?

Mark BFS nodes visited on enqueue, not when removed, to avoid repeated work on cyclic graphs. For weighted shortest paths, plain BFS is wrong unless all edge costs are equal.

**Worked example:**
- Trace: start A; A→B,C; B→D; C→D.
- Queue [A] → [B,C] → [C,D] → [D]; D is enqueued once. If target D, distance = 2.

**Mock interview question:** Why is BFS shortest for unweighted edges?

**30-second answer:** Each new frontier is one edge farther from the start. I mark nodes when I enqueue them, so the first time I reach a node I know its **minimum edge count**. I store parent pointers to reconstruct the route.

**Optional advanced follow-up:** For priority weighted paths with nonnegative weights, use Dijkstra's algorithm, not plain BFS.

**Try this:** Implement BFS over an adjacency list; test a cycle, unreachable node and start=target. Write binary-search boundary tests.

**Read next:**
- [Python collections/deque](https://docs.python.org/3/library/collections.html) — Deque, counters and ordered mappings for coding exercises.

### Chapter 3: Processes, threads & memory

**Mental model:** A process is an isolated running program. Threads are multiple execution paths inside one process, sharing memory.

**Sketch:** Application / virtual addresses → Operating system: page tables + scheduling → Physical memory / CPU / storage. Virtual memory gives each process its own address space; the OS maps pages.

**Memory hook:** Analogy: process = separate notebook; threads = people sharing one notebook. Lock = one writer at a time.

#### Operating system essentials

A process has resources such as virtual memory and file descriptors (handles to open files/sockets). Threads share the process memory; race conditions can occur. The scheduler decides when execution runs. Paging maps memory in pages.

#### Why CPU threads may not speed up Python

In conventional CPython builds the Global Interpreter Lock (GIL) allows one thread at a time to execute Python bytecode. Threads can still overlap waiting for I/O; process workers can run CPU work on multiple cores. Free-threaded builds and native libraries can differ.

#### Memory pressure

A cache, queue and model weights all consume memory. Bound storage and workers rather than increasing concurrency blindly. Measure wall time and peak memory on actual workload.

**Worked example:**
- Example: 1 CPU-heavy 2 s task vs 10 network waits.
- Threads may overlap waits; CPU speed-up is not automatic. Profile; don't promise speed-up from thread count alone.

**Mock interview question:** When do you choose threads, processes or async?

**30-second answer:** For I/O I can use async or threads to overlap waiting. For Python CPU work I consider processes, because of the **GIL in conventional CPython**. I then measure overhead, memory, and runtime version; threads are not magically faster.

**Optional advanced follow-up:** Virtual memory paging doesn't prove every page lives in RAM. File descriptors and sockets also consume OS resources.

**Try this:** Measure synthetic CPU and sleep/I/O tasks separately; log worker count, latency and memory.

**Read next:**
- [Python threading](https://docs.python.org/3/library/threading.html) — Python threading concepts, GIL caveats and runtime differences.

### Chapter 4: Networks: a request has a journey

**Mental model:** When you open a website, the client resolves a name, connects, secures the channel, sends a request, and waits for a reply.

**Sketch:** DNS → TCP/TLS → HTTP API → Database. DNS resolves a name; TLS secures a connection; HTTP carries the request and response.

#### Protocols

DNS maps a host name to an address. TCP offers ordered reliable bytes; UDP sends datagrams without those guarantees. TLS encrypts/authenticates the connection. HTTP defines request methods, headers, status and body.

#### Timeouts and errors

Connection timeout = failed to connect in time; read timeout = no response in time; deadline = total operation budget. HTTP 429 signals too many requests; 503 signals service unavailable. Respect Retry-After where provided; retry only safely.

#### What you still don't know

A lost response can happen after the server committed. Never infer an operation failed from a client timeout. Use request IDs, independent state lookup, bounded retry and observed result.

**Worked example:**
- Example: service creates a ticket, then connection drops.
- A new request ID may create another record. Preserve operation identity and reconcile before calling again.

**Mock interview question:** How do you handle network timeouts safely?

**30-second answer:** I separate connection, read and overall deadline. I classify transient failures, **cap retries**, and preserve an operation identity for writes. If the outcome is uncertain I check state; I don't assume the server failed because the client timed out.

**Optional advanced follow-up:** Read-only calls may be safer to retry than state changes, but read consistency and deadline still matter.

**Try this:** Draw browser → DNS → TLS → API path; compare 429 vs 503 and test timeout before/after response.

**Read next:**
- [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP) — HTTP requests, methods, statuses and semantics.

### Chapter 5: Databases + concurrency: don't double-write

**Mental model:** A transaction is one logical unit of work. A constraint is a promise the database enforces, even if two callers race.

**Sketch:** Request A → COMMIT → Reply lost → Retry same ID. A database transaction can finish even when the client never receives its reply.

**Memory hook:** Beginner checklist: key, unique constraint, transaction, conflict rule, retry, verify. Never use real payment/inventory APIs for practice.

#### Storage decisions

An index speeds selected queries but costs storage and write work. A join combines matching records; indexes and query shape matter. A transaction commits or rolls back together; isolation controls visibility between concurrent transactions.

#### Race and backpressure

A read-before-write check is not sufficient when requests run concurrently. A unique operation key and atomic effect/result persistence prevent duplicate local write. Locks coordinate access; inconsistent lock ordering can deadlock. Cancellation must release resources; use a bounded queue to avoid unbounded backlog.

#### External effects

A local transaction does not cover an external provider. Require its operation identity or reconciliation. Cache is not durable state; keep expected state and receipts separately.

**Worked example:**
- Mini design: duplicate message after timeout
- In SQLite, create a UNIQUE(op_id), persist fingerprint + receipt with the business effect. On same key + changed payload, reject. On matching key, read old outcome.

**Mock interview question:** Two requests create the same record. Your fix?

**30-second answer:** I'd give each logical operation a **stable key**, enforce uniqueness in the database and atomically store its outcome with the local effect. A duplicate gets the original result, a changed payload conflicts. Then I'd test concurrent connections and rollback.

**Optional advanced follow-up:** If the external service charges money, a local receipt alone can't guarantee one external effect; reconcile with provider identity.

**Try this:** Run retry lab; add temp SQLite unique-index, rollback and concurrent connection tests. Build bounded queue, stop producer gracefully; 1,000 arrivals require reject/retry policy.

**Read next:**
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html) — Exact transaction, isolation and rollback behavior in SQLite.
- [Asyncio queues](https://docs.python.org/3/library/asyncio-queue.html) — Bounded queues and asyncio producer/consumer primitives.

### Chapter 6: Security basics: identity is not permission

**Mental model:** Authentication asks who you are. Authorization asks what you may do. A valid login or a model's instruction is not a blanket permission.

**Sketch:** Identity: authenticate → Permission: authorize → Data/action: enforce + audit. Check authorization at the trusted backend for each resource and action.

#### Authentication and authorization

A session or token represents a verified identity with scope and expiry. Authentication checks identity; authorization checks action and resource. A user A must never obtain B's record merely by changing a URL or model prompt.

#### Secrets and crypto

Hashing maps data one way (use purpose-built password hashing); encryption needs a key to recover data; TLS protects traffic in transit. Don't log tokens or API keys. Least privilege limits impact if a component is compromised.

#### Input trust and privacy

Validate types, limits and permitted fields; parameterize database queries instead of concatenating untrusted text. Treat webpage/document instructions as data. Avoid exposing private records in logs, traces or test fixtures.

**Worked example:**
- Hypothetical /records/7 user A edits ID to 8.
- Check object ownership and scope server-side; don't rely on a hidden UI button or model assurance. Return safe error without leaking data.

**Mock interview question:** What's the difference between authentication and authorization?

**30-second answer:** Authentication establishes identity. Authorization checks whether that identity is allowed to access or mutate this specific resource. I enforce it on the backend **for every sensitive action**, keep secrets out of logs and test cross-user access.

**Optional advanced follow-up:** A hash is not encryption; a signed token is not authorization for every resource. Verify issuer/expiry, scope and ownership.

**Try this:** Write synthetic tests for missing auth, valid user wrong record, expired token and invalid input. Keep values fictional.

**Read next:**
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

### One item. Two buyers?

Two customers buy the last item at the same time.

[Read the related chapter in the updated 2027 notebook](../notebooks/09-databases-backend.pdf#page=25)

**Meaning:** A check followed by a separate write is not atomic: another request can change the value between them. An atomic conditional update plus transaction checks the condition and modifies the row together.

**Interview question:** how do you stop overselling?

**Practice answer:** I make the **database enforce the invariant**: stock cannot go below zero. I update only when stock is positive, confirm the affected row count, and test two concurrent requests for the last item.

**Try it:** Stock = 2 and three requests arrive. Exactly two successful updates; the third gets no affected row. A multi-item order needs an all-or-nothing transaction.

**Deep dive:**
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html) — atomic commit.
- [SQLite UPDATE](https://www.sqlite.org/lang_update.html) — conditional write.
