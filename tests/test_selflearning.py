import unittest

from upsolve_memory.pipeline import run_local_pipeline
from upsolve_memory.selflearning import run_selflearning


class SelfLearningTest(unittest.TestCase):
    def test_shortfall_to_verify_all_families(self):
        r = run_selflearning()
        self.assertEqual(r["families"], 20)
        self.assertEqual(r["shortfalls_detected"], 20)
        self.assertEqual(r["shortfalls_closed"], 20)
        self.assertEqual(r["verify_hit_rate"], 1.0)
        self.assertEqual(r["mean_verify_precision"], 1.0)
        for row in r["rows"]:
            self.assertEqual(row["hits_before"], 0)
            self.assertTrue(row["verified"])

    def test_pipeline_carries_selflearning(self):
        report = run_local_pipeline()
        sl = report["selflearning"]
        self.assertEqual(sl["shortfalls_closed"], 20)
        self.assertEqual(sl["verify_hit_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()
