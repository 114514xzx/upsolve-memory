import unittest

from upsolve_memory.cf_case_study import CASES


class TestCFCaseStudy(unittest.TestCase):
    def _check(self, case):
        for args, expected in [(t[:-1], t[-1]) for t in case["tests"]]:
            self.assertEqual(case["guarded"](*args), expected,
                             (case["cf"], args))
        self.assertTrue(
            any(case["naive"](*t[:-1]) != t[-1] for t in case["tests"]),
            (case["cf"], "naive should WA on the counterexample"))

    def test_rank_list_166a(self):
        self._check(CASES[0])

    def test_books_279b(self):
        self._check(CASES[1])

    def test_cut_ribbon_189a(self):
        self._check(CASES[2])


if __name__ == "__main__":
    unittest.main()
