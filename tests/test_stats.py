import unittest

from upsolve_memory.pipeline import run_local_pipeline
from upsolve_memory.stats import (family_stats, format_stats,
                                  mistake_distribution, summarize,
                                  token_savings)

RECORDS = [
    {"family": "a", "problem": "a1", "mode": "train", "passed": False},
    {"family": "a", "problem": "a2", "mode": "transfer_off",
     "passed": False},
    {"family": "a", "problem": "a2", "mode": "transfer_on",
     "passed": True},
    {"family": "b", "problem": "b1", "mode": "train", "passed": False},
    {"family": "b", "problem": "b2", "mode": "transfer_off",
     "passed": True},
    {"family": "b", "problem": "b2", "mode": "transfer_on",
     "passed": True},
]


class StatsTest(unittest.TestCase):
    def test_family_stats_rates(self):
        stats = family_stats(RECORDS)
        self.assertEqual(stats["a"]["train"]["pass_rate"], 0.0)
        self.assertEqual(stats["a"]["transfer_on"]["pass_rate"], 1.0)
        self.assertEqual(stats["b"]["attempts"], 3)
        self.assertEqual(stats["b"]["passed"], 2)

    def test_mistake_distribution(self):
        dist = mistake_distribution(RECORDS)
        self.assertEqual(dist["total_failed_attempts"], 3)
        self.assertEqual(dist["by_family"], {"a": 2, "b": 1})
        self.assertEqual(dist["by_mode"]["transfer_on"], {})
        self.assertEqual(
            dist["families_never_failed_with_memory"], ["a", "b"])
        self.assertAlmostEqual(sum(dist["share_by_family"].values()), 1.0)

    def test_token_savings(self):
        tok = token_savings(100.0, 1000.0)
        self.assertEqual(tok["mean_tokens_saved"], 900.0)
        self.assertAlmostEqual(tok["savings_pct"], 90.0)
        self.assertAlmostEqual(tok["full_to_slice_ratio"], 10.0)
        self.assertEqual(token_savings(0.0, 0.0)["savings_pct"], 0.0)

    def test_summarize_and_format(self):
        bench = {"mean_slice_tokens": 131.0,
                 "mean_full_context_tokens": 1335.0}
        stats = summarize(RECORDS, bench)
        self.assertEqual(stats["records"], 6)
        self.assertEqual(stats["overall_by_mode"]["train"]["passed"], 0)
        text = format_stats(stats)
        self.assertIn("transfer_on: 2/2 (100%)", text)
        self.assertIn("90.2% saved", text)

    def test_pipeline_report_carries_stats(self):
        report = run_local_pipeline()
        stats = report["stats"]
        self.assertEqual(stats["records"], 60)
        self.assertEqual(
            stats["overall_by_mode"]["transfer_on"]["pass_rate"], 1.0)
        self.assertEqual(
            stats["overall_by_mode"]["transfer_off"]["pass_rate"], 0.0)
        self.assertEqual(len(stats["by_family"]), 20)
        self.assertGreater(stats["token_savings"]["savings_pct"], 85.0)


if __name__ == "__main__":
    unittest.main()
