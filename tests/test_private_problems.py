import unittest

from upsolve_memory.agents import relevance_gate
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.private_problems import PRIVATE
from upsolve_memory.problems import LESSONS, run_tests


class TestPrivateProblems(unittest.TestCase):
    def test_guarded_passes_naive_fails(self):
        self.assertEqual(len(PRIVATE), 12)
        for family, (lesson, train, transfer) in PRIVATE.items():
            for prob in (train, transfer):
                self.assertTrue(all(r["passed"] for r in run_tests(prob, prob.guarded_code)),
                                (family, prob.id, "guarded"))
                self.assertFalse(all(r["passed"] for r in run_tests(prob, prob.naive_code)),
                                 (family, prob.id, "naive"))

    def test_gate_recalls_right_lesson_from_shared_store(self):
        store = LocalMemoryStore()
        for fam, text in LESSONS.items():
            store.memory_promote(store.memory_add(text, tags=(fam,), owner="reviewer"))
        for family, (lesson, train, transfer) in PRIVATE.items():
            store.memory_promote(store.memory_add(lesson, tags=(family,), owner="reviewer"))
        for family, (lesson, train, transfer) in PRIVATE.items():
            injected, gate = relevance_gate(store, transfer.search_query)
            self.assertEqual(gate["decision"], "inject_top1", (family, gate))
            self.assertEqual(injected[0].tags, (family,), family)


if __name__ == "__main__":
    unittest.main()
