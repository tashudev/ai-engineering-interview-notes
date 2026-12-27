import unittest
from practice.labs import TicketStore, admission_control, retrieval_metrics, retry_ticket


class RetrievalTests(unittest.TestCase):
    def test_perfect(self):
        self.assertEqual(retrieval_metrics(["a", "b"], {"a", "b"}, 2),
                         dict(precision=1, recall=1, mrr=1, ndcg=1))

    def test_duplicate_is_not_extra_hit(self):
        result = retrieval_metrics(["wrong", "a", "a"], {"a", "b"}, 3)
        self.assertAlmostEqual(result["precision"], 1 / 3)
        self.assertAlmostEqual(result["recall"], 1 / 2)
        self.assertAlmostEqual(result["mrr"], 1 / 2)

    def test_empty_relevance(self):
        self.assertEqual(retrieval_metrics(["a"], set(), 2),
                         dict(precision=0, recall=0, mrr=0, ndcg=0))

    def test_short_list_precision_fixed_k(self):
        self.assertEqual(retrieval_metrics(["a"], {"a"}, 4)["precision"], .25)

    def test_invalid_cutoff(self):
        with self.assertRaises(ValueError):
            retrieval_metrics([], set(), 0)


class RetryTests(unittest.TestCase):
    def test_response_lost_then_retry(self):
        store = TicketStore()
        self.assertEqual(retry_ticket(store, "id", "x", 2), "T-1")
        self.assertEqual(store.writes, 1)

    def test_same_id_changed_payload(self):
        store = TicketStore()
        store.create("id", "x")
        with self.assertRaises(ValueError):
            store.create("id", "y")
        self.assertEqual(store.writes, 1)

    def test_attempts_exhausted_but_commit_exists(self):
        store = TicketStore()
        with self.assertRaises(TimeoutError):
            retry_ticket(store, "id", "x", 2, lose_replies=2)
        self.assertIn("id", store.records)
        self.assertEqual(store.writes, 1)

    def test_different_ids_distinct_effects(self):
        store = TicketStore()
        store.create("id1", "x")
        store.create("id2", "x")
        self.assertEqual(store.writes, 2)

    def test_invalid_attempts(self):
        with self.assertRaises(ValueError):
            retry_ticket(TicketStore(), "id", "x", 0)


class BudgetTests(unittest.TestCase):
    def test_reserve_and_reject(self):
        self.assertEqual(admission_control([("a", 4), ("b", 5), ("c", 3)], 7),
                         {"accepted": ["a", "c"], "rejected": ["b"], "spent": 7, "remaining": 0})

    def test_zero_budget(self):
        self.assertEqual(admission_control([("a", 1)], 0)["rejected"], ["a"])

    def test_invalid_cost(self):
        with self.assertRaises(ValueError):
            admission_control([("a", 0)], 10)

    def test_reject_larger_then_accept_smaller(self):
        self.assertEqual(admission_control([("large", 100), ("small", 1)], 1)["accepted"], ["small"])


if __name__ == "__main__":
    unittest.main()
