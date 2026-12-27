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
