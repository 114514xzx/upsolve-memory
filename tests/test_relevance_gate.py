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

class TestGateInNoisySharedStore(unittest.TestCase):
    """Gate threshold/margin in one shared datapack (20 lessons +
    60 distractors) — the regime the per-family model run could
    not exercise (it injected 16/16)."""
    @classmethod
    def setUpClass(cls):
        from upsolve_memory.robustness import run_gate_robustness
        cls.r = run_gate_robustness()

    def test_symptom_queries_all_correct(self):
        m = self.r["symptom_query"]
        self.assertEqual((m["correct_inject"], m["wrong_inject"],
                          m["abstain"]), (20, 0, 0))

    def test_statement_queries_mostly_abstain_not_wrong(self):
        m = self.r["statement_query"]
        self.assertEqual(m["ungated_wrong_top1"], 11)
        self.assertLessEqual(m["wrong_inject"], 1)
        self.assertGreaterEqual(m["abstain"], 14)

    def test_irrelevant_queries_abstain(self):
        self.assertEqual(self.r["irrelevant_queries"]["abstained"], 5)
