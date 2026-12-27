"""Dependency-free reference implementations for interview practice.

Synthetic examples only. No provider calls, user data, or production-SLA claims.
"""
from collections import Counter
from dataclasses import dataclass, field
from math import log2
from typing import Iterable


def retrieval_metrics(ranked: Iterable[str], relevant: set[str], k: int) -> dict[str, float]:
    """Binary relevance, unique results, fixed-k precision; zero for empty relevance."""
    if k < 1:
        raise ValueError("k must be positive")
    hits = []
    seen = set()
    for doc in list(ranked)[:k]:
        hits.append(int(doc in relevant and doc not in seen))
        seen.add(doc)
    ideal = sum(1 / log2(i + 2) for i in range(min(k, len(relevant))))
    dcg = sum(hit / log2(i + 2) for i, hit in enumerate(hits))
    return {
        "precision": sum(hits) / k,
        "recall": sum(hits) / len(relevant) if relevant else 0.0,
        "mrr": next((1 / (i + 1) for i, hit in enumerate(hits) if hit), 0.0),
        "ndcg": dcg / ideal if ideal else 0.0,
    }


@dataclass
class TicketStore:
    """In-memory idempotency reference. Not durable and not thread-safe."""
    records: dict[str, tuple[str, str]] = field(default_factory=dict)
    writes: int = 0

    def create(self, operation_id: str, title: str, *, lose_reply: bool = False) -> str:
        if not operation_id or not title:
            raise ValueError("operation id and title required")
        if operation_id in self.records:
            existing_title, ticket_id = self.records[operation_id]
            if title != existing_title:
                raise ValueError("same operation id, different payload")
        else:
            self.writes += 1
            ticket_id = f"T-{self.writes}"
            self.records[operation_id] = (title, ticket_id)
        if lose_reply:
            raise TimeoutError("reply lost after commit")
        return ticket_id


def retry_ticket(store: TicketStore, operation_id: str, title: str, attempts: int,
                 lose_replies: int = 1) -> str:
    """Retry only a simulated lost reply, preserving the original operation id."""
    if attempts < 1 or lose_replies < 0:
        raise ValueError("invalid attempt count")
    for i in range(attempts):
        try:
            return store.create(operation_id, title, lose_reply=i < lose_replies)
        except TimeoutError:
            if i == attempts - 1:
                raise
    raise AssertionError("unreachable")


def admission_control(requests: Iterable[tuple[str, int]], budget: int) -> dict[str, object]:
    """Deterministic token reserve simulation; rejects before spending.

    Budget is a single total, not a real provider-specific window or quota.
    """
    if budget < 0:
        raise ValueError("budget must be nonnegative")
    remaining = budget
    accepted = []
    rejected = []
    counts = Counter()
    for request_id, cost in requests:
        if cost < 1:
            raise ValueError("cost must be positive")
        if cost > remaining:
            rejected.append(request_id)
            counts["rejected"] += 1
        else:
            accepted.append(request_id)
            remaining -= cost
            counts["accepted"] += 1
    return {"accepted": accepted, "rejected": rejected, "spent": budget - remaining,
            "remaining": remaining}


def main() -> None:
    import json
    result = retrieval_metrics(["wrong", "doc-A", "doc-A", "doc-C"], {"doc-A", "doc-B"}, 3)
    store = TicketStore()
    ticket = retry_ticket(store, "request-42", "Reset demo account", 2)
    print(json.dumps({
        "fixture": "synthetic interview examples",
        "retrieval": result,
        "retry": {"ticket": ticket, "writes": store.writes},
        "admission": admission_control([("A", 4), ("B", 5), ("C", 3)], 7),
    }, indent=2))


if __name__ == "__main__":
    main()
