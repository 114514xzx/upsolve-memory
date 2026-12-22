import unittest

from upsolve_memory.robustness import run_robustness


class RobustnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_robustness()

    def test_symptom_query_survives_noise(self):
        # 20 real lessons + 60 distractors in ONE shared datapack:
        # symptom-phrased recall must still rank the right lesson first.
        m = self.result["symptom_query"]
        self.assertEqual(m["top1_hit_rate"], 1.0)
        self.assertEqual(m["top3_hit_rate"], 1.0)

    def test_statement_query_is_the_honest_weak_spot(self):
        # Raw title+statement queries are measurably weaker under
        # keyword ranking; pin the gap so docs cannot overclaim.
        s = self.result["statement_query"]
        self.assertLess(s["top1_hit_rate"], 1.0)
        self.assertGreaterEqual(s["top3_hit_rate"], s["top1_hit_rate"])


if __name__ == "__main__":
    unittest.main()
