import unittest
from upsolve_memory.agents import relevance_gate, ModelBackedSolver
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.problems import FAMILIES, LESSONS

def store_with(families):
    s = LocalMemoryStore()
    for f in families:
        s.memory_promote(s.memory_add(LESSONS[f], tags=(f,), owner="reviewer"))
    return s

class TestGate(unittest.TestCase):
    def test_relevant_top1_injected(self):
        s = store_with(["sort_tiebreak_order", "dp_base_case"])
        got, info = relevance_gate(s, "sort tiebreak score descending name ascending")
        self.assertEqual(info["decision"], "inject_top1")
        self.assertEqual(got[0].tags, ("sort_tiebreak_order",))

    def test_weak_recall_injects_nothing(self):
        s = store_with(["dp_base_case"])
        got, info = relevance_gate(s, "quantum chromodynamics lattice gauge")
        self.assertEqual(got, [])

    def test_at_most_one_lesson(self):
        s = store_with(list(LESSONS)[:10])
        got, _ = relevance_gate(s, FAMILIES["dp_base_case"][1].search_query)
        self.assertLessEqual(len(got), 1)

    def test_prompt_frames_lesson_conditionally(self):
        s = store_with(["sort_tiebreak_order"])
        solver = ModelBackedSolver(s, code_generator=lambda p: "def solve(e):\n return ()\n")
        out = solver.attempt(FAMILIES["sort_tiebreak_order"][1], use_memory=True)
        self.assertIn("only if it matches", out["prompt"])
        self.assertEqual(out["gate"]["decision"], "inject_top1")

if __name__ == "__main__":
    unittest.main()
