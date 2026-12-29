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

<!-- expanded-field-notes:start -->

## Expanded handwritten study chapters

Use each chapter as a learning progression: plain-language mental model, concept, example, spoken answer, optional advanced follow-up, and a practical task. Worked examples are illustrative unless a reproducible project is explicitly linked.

### Chapter 1: Start coding by saying the invariant

**Mental model:** An interviewer needs to hear your thinking. Define input, expected result, constraints and what stays true before writing the loop.

**Sketch:** Clarify → Examples → Invariant → Code → Test. Explain why the solution works, not just what framework or function you remember.

#### Two sum / hash map

For target t, scan number x and check whether t-x already appeared. Only then store x and its index, preventing use of the same element twice. Expected O(n) time, O(n) space; handle no pair, duplicates and exact pair.

#### Valid brackets / stack

Push every opener. On a closer, pop and verify the match; reject an empty stack or wrong order. The stack stores unmatched openers. End with empty stack; O(n) time and O(n) worst-case space.

#### Explain constraints

Ask if multiple two-sum choices are allowed, whether indices or values are needed, whether content may include non-bracket chars. Avoid assuming ambiguous input. Test examples before optimizing.

**Worked example:**
- Trace nums=[2,7,11,15], target=9: seen={} → {2:0}. At x=7, check 2 → answer (0,1).
- For [3,3], target=6: first 3 stored; second matches first. One [3] cannot match itself.

**Mock interview question:** How would you solve two sum aloud?

**30-second answer:** I'd keep a dictionary of earlier values and their indexes. For each x, I check target minus x before storing it, so I can't reuse the same index. This gives **expected O(n) time and O(n) memory**. I'd test duplicates and no solution.

**Optional advanced follow-up:** In sorted input, two pointers can reduce extra memory. But sorting changes index positions and costs O(n log n) if not already sorted.

**Try this:** Implement two sum and valid brackets from scratch. Test no pair, same index, nested/missing/wrong closers and empty input.

**Read next:**
- [Python data structures](https://docs.python.org/3/tutorial/datastructures.html) — Python list, set and dict examples.
- [Python tutorial](https://docs.python.org/3/tutorial/) — Beginner Python language exercises.

### Chapter 2: Intervals & top-k: sort only what you need

**Mental model:** When events overlap, sorting lets you scan them once. When only the best k items matter, avoid unnecessarily sorting everything.

**Sketch:** [1,3] → [2,5] → [6,7] → Merged. Closed intervals [1,3] and [2,5] overlap → [1,5]. State touching-boundary convention.

**Memory hook:** Memory hook: merge = sort then sweep. Top-k = count then keep only k candidates.

#### Merge intervals

Sort by start. Keep the last merged interval; if new start is within its end under your boundary definition, extend the end to max. Otherwise append. O(n log n) sort + O(n) scan. For closed intervals, touching endpoints overlap; for half-open, they may not.

#### Top-k frequent tokens

Count occurrences with a map. Sorting counts gives O(v log v) for vocabulary v (plus O(n) counting). A heap of size k yields O(v log k) after counting. Explain tie behavior and whether k > vocabulary is valid.

#### Complexities and tests

Separate n input tokens from v unique tokens. A heap doesn't maintain complete sorted order, only easy min/max access. Test empty, ties, disjoint intervals, touching convention and k=0.

**Worked example:**
- Intervals [1,3],[2,5],[6,7] → [1,5],[6,7].
- Freq tokens [a,b,a,c,b,a] → a:3,b:2,c:1; top2 = [a,b]. State stable tie rule.

**Mock interview question:** Which is better for top-k, sort or heap?

**30-second answer:** If I need all results sorted, sorting is simple. If k is small compared with vocabulary size, I'd count and use a **heap of size k** so I don't sort everything. I'll state complexity and tie policy, and test empty and oversized k.

**Optional advanced follow-up:** For an unbounded stream and approximate heavy hitters, a count sketch may reduce memory, but explain accuracy guarantees separately.

**Try this:** Implement sorted interval merge and top-k using a heap; document endpoint and tie conventions.

**Read next:**
- [Python heapq](https://docs.python.org/3/library/heapq.html) — Heap invariants and top-k helpers.

### Chapter 3: BFS & LRU: time, order and state

**Mental model:** BFS explores nearest nodes first. A Least Recently Used (LRU) cache remembers which keys were accessed most recently and evicts the oldest.

**Sketch:** A → B → C → D → E. BFS marks visited on enqueue, so cycles and repeated neighbors don't create extra work.

#### Unweighted shortest path

BFS starts with queue [start], distance 0. For each neighbor not visited, mark, record distance+1 and predecessor, enqueue. First visit has shortest edge count. Reconstruct path by following predecessor from target; if not reached, return explicit unreachable.

#### LRU data structure

Map provides expected O(1) lookup; ordered structure tracks least-to-most recent access (e.g. OrderedDict or doubly linked list). Get moves key to most recent; put updates/moves key and evicts least recent when capacity exceeded.

#### Why tests matter

BFS: empty graph, unreachable, cycle, start=target; LRU: capacity 1, existing key update, miss, access order and eviction. State behavior for capacity 0 rather than silently inventing it.

**Worked example:**
- LRU cap 2: put(A), put(B), get(A), put(C).
- Order B,A before C; evict B; now A,C. Test that updating A doesn't grow key count.

**Mock interview question:** Why use both a map and order structure for LRU?

**30-second answer:** The map finds an item in expected constant time. The order structure tells me which item was least recently used and lets me move an accessed item to the end. Together they support **lookup and eviction efficiently**. I'd test order after reads and updates.

**Optional advanced follow-up:** A cache may store stale entries; a production cache needs invalidation and capacity policy. It is not a durable database.

**Try this:** Implement BFS with parent pointers and LRU. Test cycles/unreachable and recency/update/eviction.

**Read next:**
- [Python collections](https://docs.python.org/3/library/collections.html) — Deque, counters and ordered mappings for coding exercises.

### Chapter 4: Bounded workers and safe pagination

**Mental model:** Concurrency means several tasks can make progress. A bound limits how many resources they may consume. Pagination returns a large list in small pages.

**Sketch:** Work → Queue max N → Workers ≤ M → Results. A semaphore limits active tasks; a bounded queue limits waiting tasks.

**Memory hook:** Bound both active AND waiting work. For cursor pages, write down what makes progress and when you stop.

#### Bounded execution

A semaphore admits at most M simultaneous tasks; bounded queue caps waiting work. Release permits in finally/context manager even on exception or cancellation. Define cancellation, max concurrency, worker error and shutdown behavior.

#### Pagination

A cursor identifies the next position in stable ordering. Detect repeated cursors (infinite loop risk), empty pages and duplicates. If data changes between requests, snapshot/version or stable keyset policy matters; offset pages can skip or duplicate.

#### Safe retry

Test timeout after operation commits, use stable IDs for writes. For paginated reads, record the last cursor and unique identities; apply bounded retries/deadline. Do not keep fetching forever.

**Worked example:**
- Cursor p1→p2→p2: stop or raise repeated-cursor error.
- If 100 tasks arrive and concurrency 4, use a finite queue and define what happens when full.

**Mock interview question:** How do you protect an API client from overload?

**30-second answer:** I cap concurrent tasks and queue size, use an explicit deadline and cancellation, and release resources even on errors. For pagination I use stable ordering, **detect repeated cursors** and deduplicate records. That avoids unbounded workers and loops.

**Optional advanced follow-up:** Bounded concurrency alone doesn't rate-limit time; a token bucket or similar policy may also be needed.

**Try this:** Implement queue/semaphore with cancellation/error tests. Simulate repeated cursor, empty page, duplicate record and changed dataset.

**Read next:**
- [Asyncio queues](https://docs.python.org/3/library/asyncio-queue.html) — Bounded queues and asyncio producer/consumer primitives.
- [Asyncio synchronization](https://docs.python.org/3/library/asyncio-sync.html) — Semaphore, locks and cancellation-aware resource management.

### Chapter 5: Debugging: reproduce before patching

**Mental model:** Debugging is a disciplined way to find the broken assumption. Change one variable at a time and prove the old behavior fails.

**Sketch:** Reproduce → Isolate → Observe → Fix → Verify. A minimal regression test is stronger than a one-off successful rerun.

#### Scenario A: duplicate retrieval

Inspect index, candidate merge and rerank result. Define unique evidence IDs and metric before measuring. If three hits are one document, don't count three gains. Add a regression test with duplicate IDs.

#### Scenario B: repeated timeouts

Observe queue age, service-time distribution, dependency spans, arrival rate and cancellation. Distinguish overload, slow dependency and deadlock. Bound retry, reject new work, verify recovery rather than just raising timeout.

#### Scenario C: local passes, CI fails

Compare language/dependency versions, OS, case-sensitive paths, timezone, config, network and hidden machine state. Pin dependencies and build minimal reproduction. Avoid claiming green CI until that exact commit's checks finish.

**Worked example:**
- Debug flow: minimal input ⇒ expected vs actual ⇒ isolate variable ⇒ fix ⇒ fresh regression.
- Example: result IDs [A,A,B]. Expected unique [A,B]; isolate merge; test failed old merge and passed fix.

**Mock interview question:** Tell me how you troubleshoot a bug.

**30-second answer:** I begin by reproducing a small failing case and recording expected versus actual. I isolate the layer, inspect evidence without leaking secrets, make the **smallest corrective change**, then run a fresh regression and relevant failure paths. I state what I haven't tested.

**Optional advanced follow-up:** If errors only occur under real traffic, create a safe synthetic reproducer and capture relevant redacted traces; avoid unverified guesses.

**Try this:** Practice all three scenarios; run retrieval fixture and test duplicate handling; reproduce CI-only failure with fixed environment.

**Read next:**
- [Python unittest](https://docs.python.org/3/library/unittest.html) — Regression cases, test runner and assertions.
- [OpenTelemetry](https://opentelemetry.io/docs/) — Traces, metrics, logs and instrumentation.

### Chapter 6: 45-minute mock coding round

**Mental model:** The goal is not a perfect memorized solution. Show how you clarify, solve, verify and discuss alternatives under realistic time.

**Sketch:** 0–5 clarify → 5–10 invariant → 10–30 code → 30–40 tests → 40–45 tradeoffs. Speak naturally; name the invariant, give examples, then explain limits.

**Memory hook:** Mental script: clarify → invariant → implement → tests → limitations. If stuck, explain a correct baseline first.

#### Start in 5 minutes

Ask input size, valid values, no-solution behavior and expected outputs. Hand trace 2–3 examples including one edge case. Say the invariant. Choose data structure according to access pattern, not memorized code.

#### Implement and test

Write small functions, meaningful names and explicit errors. Run ordinary unit cases and negative/edge cases. For asynchronous tasks, test cancellation and resource release. For API calls, avoid actual irreversible test actions.

#### Discuss alternatives

Count complexity with input variables defined. Mention trade-off, limitations and next measure. A failed test is useful if you can show why and fix it. Explain any AI assistance truthfully; only claim what you understand and verified.

**Worked example:**
- Practice: 2-sum + BFS + LRU in your language. Write inputs and expected outputs first.
- Then test empty, duplicates, cycles, unreachable and eviction. Review complexity and a failing test.

**Mock interview question:** What if you don't know the optimal solution immediately?

**30-second answer:** I'd explain a correct simple baseline first, show its complexity and test edge cases. Then I'd look at the **access pattern or invariant** that makes improvement possible. I would rather show correct reasoning than bluff a memorized algorithm.

**Optional advanced follow-up:** Check first-person integrity: can you explain every line and why each test exists? Don't claim generated code is your independent implementation.

**Try this:** Time yourself with 45-minute script; implement independently; record a natural 30-second explanation and test failure.

**Read next:**
- [Python tutorial](https://docs.python.org/3/tutorial/) — Beginner Python language exercises.
- [System Design Primer](https://github.com/donnemartin/system-design-primer) — Open educational system-design explanations and practice questions.

### Chapter checklist

- Explain each concept in your own words before memorizing technical language.
- Speak the sample answer naturally; change it to match what you actually know and did.
- Complete the practical task and test a failure or edge case.
- Explain which assumptions, environment, data and limits your results have.
- Return to the original notebooks for deeper study; these are supplemental pages, not a replacement.

<!-- expanded-field-notes:end -->

<!-- study-experiments:start -->

## Illustrated study experiments

### The bracket check that lies

Input: ([)]  /  same counts, wrong nesting.

[Read the related chapter in the updated 2027 notebook](../notebooks/05-coding-and-debugging.pdf#page=23)

**Meaning:** A stack is last-in, first-out. Read left to right: push opening symbols; for a closing symbol, compare it to the top and pop only if it matches. The final stack must be empty.

**Interview question:** why not just count brackets?

**Practice answer:** Counts do not capture order. A **stack preserves nesting**. I process each character once, reject mismatches or an empty-stack pop, and require an empty stack at the end. Time O(n), extra space O(n).

**Try it:** Trace ([]). Each close matches the top, and the stack becomes empty. Now test an early closing bracket, an unmatched opening bracket and empty input.

**Deep dive:**
- [Python data structures](https://docs.python.org/3/tutorial/datastructures.html) — list as stack.
- [Python unittest](https://docs.python.org/3/library/unittest.html) — edge-case tests.
