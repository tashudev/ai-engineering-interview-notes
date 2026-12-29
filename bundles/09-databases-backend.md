# Databases and backend

Start here: say the concept in your own words, draw the worked scenario, answer aloud, then try a small independent exercise. These are fictional teaching examples, not actual company interview questions.

## Start from zero: mental vocabulary
- **Database / table / row / column:** organized durable data; a schema defines permitted shape. SQL (Structured Query Language) expresses queries and changes; a primary key identifies a row, a foreign key relates records.
- **Index:** extra lookup structure; improves certain reads but adds storage and write work. A query plan describes how a database executes a query.
- **Join:** combines matching rows; a NULL means missing/unknown value, not zero. Cardinality is how many rows may match.
- **ACID:** Atomicity, Consistency, Isolation, Durability. Distinguish transaction guarantees from the consistency of distributed copies; choose isolation appropriate to concurrent anomalies.
- **Cache:** a faster copy of data. TTL (time to live) limits lifetime; invalidation removes stale copies. Critical reads may need stronger guarantees.
- **API (Application Programming Interface):** a contract for input/output, auth and errors. HTTP API semantics, validation and database constraints complement each other.
**Learn in this order:** schema/index -> joins -> transaction -> cache -> API boundary. Build small SQL queries using fictional local data.

<!-- study-experiments:start -->

## Illustrated study experiments

### Why can an index find a row faster?

Imagine 8 records and a search for customer 42.

[Read the related chapter in the 2027 expanded notebook](../notebooks/09-databases-backend.pdf#page=17)

**Meaning:** An index stores an extra searchable structure. A B-tree-style index narrows ranges and points to matching rows; the actual layout differs from this simplified binary sketch. Indexes cost disk space and write maintenance.

**Interview question:** when should you add an index?

**Practice answer:** I start with a slow query and its access pattern, then inspect the execution plan. I index selective filters or useful ordering and measure reads and writes. An index is a trade-off, not an automatic speedup.

**Try it:** Query filters customer_id and sorts by created_at. Test a composite index, inspect the plan, and compare write overhead. An index may be skipped for small/low-selectivity data.

**Deep dive:**
- [SQLite query planner](https://www.sqlite.org/queryplanner.html) — index selection.
- [PostgreSQL indexes](https://www.postgresql.org/docs/current/indexes.html) — index trade-offs.

### Join two tables without losing customers

We want every customer and their optional order.

[Read the related chapter in the 2027 expanded notebook](../notebooks/09-databases-backend.pdf#page=10)

**Meaning:** An INNER JOIN keeps matching rows. A LEFT JOIN keeps each left row even if no right row matches; missing right columns are NULL. One-to-many matches can multiply rows, so aggregation must use the right grain.

**Interview question:** INNER vs LEFT JOIN?

**Practice answer:** I use an INNER JOIN when both sides must match; a LEFT JOIN when the left records must remain. I check cardinality and **NULL handling** because one customer can have multiple orders.

**Try it:** COUNT(*) includes Ravi's row. COUNT(order_id) would not count the missing order; group by customer ID, not just the name, to avoid merging different users.

**Deep dive:**
- [PostgreSQL joins](https://www.postgresql.org/docs/current/tutorial-join.html) — join semantics.
- [PostgreSQL aggregates](https://www.postgresql.org/docs/current/functions-aggregate.html) — NULL and counts.

### Money moved halfway is not a transfer

Starting balances: A has 100, B has 50.

[Read the related chapter in the 2027 expanded notebook](../notebooks/09-databases-backend.pdf#page=21)

**Meaning:** Atomicity means all-or-nothing. Consistency means defined invariants hold; isolation controls interference between concurrent transactions; durability preserves committed state under the database's guarantees.

**Interview question:** explain ACID with an example

**Practice answer:** I put both changes in one database transaction. If either fails, roll back; if both succeed, commit. I check the balance invariant and concurrent transfer behavior. I choose an **isolation level** for the anomaly risks.

**Try it:** A second transaction reads an uncommitted debit. Prevent dirty reads where supported, and test the actual database isolation guarantees. External transfers need additional coordination.

**Deep dive:**
- [PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html) — atomic operations.
- [Transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) — concurrent anomalies.

### Why does a price stay old after an update?

A customer sees 100 even though the database says 120.

[Read the related chapter in the 2027 expanded notebook](../notebooks/09-databases-backend.pdf#page=29)

**Meaning:** A cache speeds repeat reads but stores copies. After a database update, a stale cache can violate expectations. A time-to-live bounds age approximately; invalidation removes copies, but races and failures still matter.

**Interview question:** how would you keep a cache consistent?

**Practice answer:** I define allowed staleness and the source of truth. For cache-aside, update the database then invalidate the relevant key and refill on miss. I test stale-read races and avoid storing sensitive data indiscriminately.

**Try it:** If invalidation fails after commit, old values may remain until expiry. For critical reads, bypass cache or use a stronger version-aware strategy.

**Deep dive:**
- [Redis client-side caching](https://redis.io/docs/latest/develop/reference/client-side-caching/) — invalidation concept.
- [HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching) — freshness semantics.

### A bad request shouldn't create a bad row

Design POST /orders with a clear contract.

[Read the related chapter in the 2027 expanded notebook](../notebooks/09-databases-backend.pdf#page=39)

**Meaning:** An API contract specifies accepted inputs, output shape and errors. Validate untrusted input at the boundary, authorize the operation, and keep database invariants. A 400 or 422 may represent validation depending on the contract.

**Interview question:** what makes a good API?

**Practice answer:** I define a clear schema, HTTP semantics and error responses; validate and authorize on the server; protect side effects with appropriate transactions and retry rules. I test valid inputs, invalid inputs and unauthorized access.

**Try it:** What if quantity is 2 but stock is 1? The contract should return a defined conflict or business error and create no incomplete order.

**Deep dive:**
- [OpenAPI spec](https://spec.openapis.org/oas/latest.html) — machine-readable contracts.
- [MDN HTTP statuses](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) — response semantics.
