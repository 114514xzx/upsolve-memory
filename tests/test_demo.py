import unittest

from upsolve_memory.agents import Coach, Reviewer, Solver, seed_knowledge
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.problems import INSERT, MERGE, run_tests


class StoryArcTest(unittest.TestCase):
    def setUp(self):
        self.store = LocalMemoryStore()
        seed_knowledge(self.store)

    def test_fresh_solver_fails_touching_endpoint(self):
        attempt = Solver(self.store).attempt(MERGE, use_memory=False)
        self.assertFalse(attempt["passed"])

    def test_shared_memory_prevents_repeat_mistake(self):
        solver = Solver(self.store)
        Reviewer(self.store).review_failure(
            MERGE, solver.attempt(MERGE, use_memory=False))
        self.assertFalse(Solver(self.store).attempt(INSERT, use_memory=False)["passed"])
        remembered = Solver(self.store).attempt(INSERT, use_memory=True)
        self.assertTrue(remembered["passed"])
        self.assertTrue(remembered["recalled"])

    def test_private_memory_is_not_shared_until_promoted(self):
        mid = self.store.memory_add("secret interval note", ("interval",), "solver")
        self.assertEqual(self.store.context_search("interval")["memories"], [])
        self.store.memory_promote(mid)
        self.assertEqual(len(self.store.context_search("interval")["memories"]), 1)

    def test_slice_is_smaller_than_full_context(self):
        solver = Solver(self.store)
        Reviewer(self.store).review_failure(
            MERGE, solver.attempt(MERGE, use_memory=False))
        ctx = self.store.context_search("inclusive_endpoints interval")
        self.assertLess(ctx["slice_tokens"], self.store.full_context_tokens())

    def test_coach_plan_uses_shared_lessons(self):
        solver = Solver(self.store)
        Reviewer(self.store).review_failure(
            MERGE, solver.attempt(MERGE, use_memory=False))
        plan = Coach(self.store).upsolve_plan()
        self.assertTrue(any("inclusive_endpoints" in line for line in plan))

    def test_guarded_code_passes_all_seed_tests(self):
        for problem in (MERGE, INSERT):
            results = run_tests(problem, problem.guarded_code)
            self.assertTrue(all(r["passed"] for r in results), problem.id)


if __name__ == "__main__":
    unittest.main()


class BenchmarkTest(unittest.TestCase):
    def test_all_families_transfer_with_memory(self):
        from upsolve_memory.benchmark import run_benchmark
        result = run_benchmark()
        self.assertEqual(result["families"], 20)
        self.assertEqual(result["train_pass_rate"], 0.0)
        self.assertEqual(result["transfer_memory_off_pass_rate"], 0.0)
        self.assertEqual(result["transfer_memory_on_pass_rate"], 1.0)
        self.assertEqual(result["mean_recall_precision"], 1.0)
        self.assertLess(result["mean_slice_tokens"],
                        result["mean_full_context_tokens"])

    def test_every_family_has_lesson_and_checklist(self):
        from upsolve_memory.problems import (ALL_PROBLEMS, FAMILIES,
                                              KB_CHECKLISTS, LESSONS)
        self.assertEqual(len(ALL_PROBLEMS), 40)
        self.assertEqual(set(LESSONS), set(FAMILIES))
        self.assertEqual(set(KB_CHECKLISTS), set(FAMILIES))
        for train, transfer in FAMILIES.values():
            self.assertTrue(train.search_query)
            self.assertEqual(train.search_query, transfer.search_query)

    def test_every_naive_fails_and_guarded_passes(self):
        from upsolve_memory.problems import ALL_PROBLEMS
        for problem in ALL_PROBLEMS:
            naive = run_tests(problem, problem.naive_code)
            guarded = run_tests(problem, problem.guarded_code)
            self.assertFalse(all(r["passed"] for r in naive), problem.id)
            self.assertTrue(all(r["passed"] for r in guarded), problem.id)


class ModelBackedSolverTest(unittest.TestCase):
    def test_prompt_carries_recalled_lesson_and_code_runs(self):
        from upsolve_memory.agents import ModelBackedSolver
        store = LocalMemoryStore()
        seed_knowledge(store)
        solver = Solver(store)
        Reviewer(store).review_failure(
            MERGE, solver.attempt(MERGE, use_memory=False))
        prompts = []
        def fake_model(prompt):
            prompts.append(prompt)
            return INSERT.guarded_code
        attempt = ModelBackedSolver(store, fake_model).attempt(
            INSERT, use_memory=True)
        self.assertTrue(attempt["passed"])
        self.assertIn("Inclusive interval endpoints", prompts[0])

    def test_no_generator_falls_back_to_deterministic(self):
        from upsolve_memory.agents import ModelBackedSolver
        store = LocalMemoryStore()
        seed_knowledge(store)
        attempt = ModelBackedSolver(store).attempt(MERGE, use_memory=False)
        self.assertFalse(attempt["passed"])
