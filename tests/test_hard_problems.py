import unittest

from upsolve_memory.hard_problems import HARD_FAMILIES
from upsolve_memory.problems import FAMILIES, run_tests


class HardProblemsTest(unittest.TestCase):
    def test_eight_families_all_known(self):
        self.assertEqual(len(HARD_FAMILIES), 16)
        for family in HARD_FAMILIES:
            self.assertIn(family, FAMILIES)

    def test_guarded_passes_naive_fails(self):
        for family, problem in HARD_FAMILIES.items():
            with self.subTest(family=family):
                self.assertTrue(all(
                    r["passed"]
                    for r in run_tests(problem, problem.guarded_code)))
                self.assertFalse(all(
                    r["passed"]
                    for r in run_tests(problem, problem.naive_code)))

    def test_five_tests_each(self):
        for problem in HARD_FAMILIES.values():
            self.assertEqual(len(problem.tests), 5)


if __name__ == "__main__":
    unittest.main()
