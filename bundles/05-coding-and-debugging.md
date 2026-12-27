# 05 / Coding and debugging interviews

**Goal:** practice solving the problem aloud, writing a small correct implementation and testing edge cases. These are preparation exercises, not leaked interview questions.

| Topic | Understand | Practice |
|---|---|---|
| Two sum | Store each seen number and its index. For target t, check t-x before adding x; this avoids reusing the same element. | Hash map / No pair, exact pair, duplicate numbers, same index rejected |
| Valid brackets | Push opening tokens; on a closer, pop and check its matching opener. Reject missing or extra closers. | Stack / empty, nested, missing closer, wrong order |
| Merge intervals | Sort by start; extend the last interval only if overlap under the chosen boundary convention. | Sort and scan / touching intervals under stated convention, disjoint, overlapping, empty |
| Top-k frequent tokens | Count occurrences, then use a heap of size k or sorting. State tie behavior and complexity. | Counter + heap / ties, k greater than vocabulary, empty |
| Shortest unweighted path | BFS traverses increasing distance layers. Mark visited on enqueue and retain predecessors for path reconstruction. | BFS with visited set / unreachable, cycles, start equals target |
| LRU cache | Expected O(1) lookup via map; maintain recency via ordered structure. Evict least recent when capacity is exceeded. | Ordered map or linked list + map / capacity 1, update, eviction, access order |
| Bounded task execution | Limit concurrency using a semaphore or bounded queue; ensure permits are released even on exception and cancellation. | Queue/semaphore / empty work, cancellation, worker error, max concurrency |
| API pagination | A cursor identifies a position in deterministic ordering. Detect repeated cursors and duplicates if updates occur. | Cursor and stable ordering / duplicated cursor, empty page, concurrent updates |

## Debugging round: use a repeatable process

1. Reproduce: minimal input, expected vs actual.
2. Isolate: reduce variables; distinguish network, data, model, and harness failure.
3. Observe: record an ID and inspect logs/trace without exposing secrets.
4. Fix: smallest change that restores the invariant; test the regression first if feasible.
5. Verify: rerun a fresh process and failure paths, state what you did not test.

### Scenario A: a retrieval system returns the same document 3 times

Identify where duplication occurs (index, rerank merge, results). Define metric before measuring. Never report three relevant results for one unique evidence item. Use the retrieval fixture to verify.

### Scenario B: workers repeatedly time out

Measure queue age, service time distribution and arrival rate. Decide whether overload, dependency slowdown or a deadlock caused it. Limit retries, reject/pause new work, validate cancellation and recovery. Do not simply increase the timeout.

### Scenario C: code works locally but fails in CI

Compare language/dependency versions, OS, config, timezone, filesystem case sensitivity and network assumptions. Make a minimal reproducer. Pin dependencies with a lockfile and remove hidden machine-specific configuration.

## 45-minute practice script

5 min clarify; 5 min examples and invariant; 20 min implementation; 10 min test and complexity; 5 min discuss alternatives. Use any language you can actually explain, not just one you have seen.
