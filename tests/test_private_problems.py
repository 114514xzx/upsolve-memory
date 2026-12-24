import unittest

from upsolve_memory.agents import relevance_gate
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.private_problems import ALL_PRIVATE, PRIVATE
from upsolve_memory.problems import LESSONS, run_tests


class TestPrivateProblems(unittest.TestCase):
    def test_guarded_passes_naive_fails(self):
        self.assertEqual(len(PRIVATE), 12)
        self.assertEqual(len(ALL_PRIVATE), 24)
        for family, (lesson, train, transfer) in ALL_PRIVATE.items():
            for prob in (train, transfer):
                self.assertTrue(all(r["passed"] for r in run_tests(prob, prob.guarded_code)),
                                (family, prob.id, "guarded"))
                self.assertFalse(all(r["passed"] for r in run_tests(prob, prob.naive_code)),
                                 (family, prob.id, "naive"))

    def test_gate_recalls_right_lesson_from_shared_store(self):
        store = LocalMemoryStore()
        for fam, text in LESSONS.items():
            store.memory_promote(store.memory_add(text, tags=(fam,), owner="reviewer"))
        for family, (lesson, train, transfer) in ALL_PRIVATE.items():
            store.memory_promote(store.memory_add(lesson, tags=(family,), owner="reviewer"))
        correct = 0
        for family, (lesson, train, transfer) in ALL_PRIVATE.items():
            injected, gate = relevance_gate(store, transfer.search_query)
            if injected and injected[0].tags == (family,):
                correct += 1
            else:  # gate may abstain, but must never inject a wrong lesson
                self.assertEqual(injected, [], (family, gate))
        self.assertGreaterEqual(correct, 23)


if __name__ == "__main__":
    unittest.main()
