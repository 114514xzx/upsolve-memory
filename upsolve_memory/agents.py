"""Three agents sharing one datapack: Solver, Reviewer, Coach.

Deterministic on purpose: the demo must run with no paid model and no
API key.  A model-backed solver can later replace `Solver.attempt`'s
code choice; the memory contract around it stays the same.
"""
from __future__ import annotations

from .memory_store import LocalMemoryStore
from .problems import KB_DOCS, LESSONS, Problem, run_tests


GATE_MIN_COVERAGE = 0.30   # symptom-term coverage needed to inject
GATE_MIN_MARGIN = 1.25     # top-1 must beat runner-up by this factor


def relevance_gate(store, query: str):
    """Decide which recalled lessons may enter a prompt.

    Lesson injection is not free: Qwen3-30B hard run flipped one
    problem pass->fail with memory on (15/16 off vs 14/16 on), i.e. a
    recalled lesson can distract. Gate: inject at most the top-1
    lesson, only if it covers >=30% of the symptom query's weighted
    terms and clearly outranks the runner-up; ambiguous or weak
    recall injects nothing (fall back to unaided solving).
    Returns (injected_memories, gate_info)."""
    scored = store.memory_search_scored(query, shared_only=True)
    if not scored:
        return [], {"decision": "no_recall", "coverage": 0.0}
    cov, top = scored[0]
    runner = scored[1][0] if len(scored) > 1 else 0.0
    info = {"coverage": round(cov, 3), "runner_up": round(runner, 3),
            "candidates": len(scored)}
    if cov < GATE_MIN_COVERAGE:
        return [], {**info, "decision": "below_threshold"}
    if runner and cov < GATE_MIN_MARGIN * runner:
        return [], {**info, "decision": "ambiguous"}
    return [top], {**info, "decision": "inject_top1"}


class Solver:
    name = "solver"

    def __init__(self, store: LocalMemoryStore):
        self.store = store

    def attempt(self, problem: Problem, *, use_memory: bool) -> dict:
        cid = self.store.conversation_create(f"{self.name}: {problem.title}")
        recalled, gate = [], None
        if use_memory:
            recalled, gate = relevance_gate(self.store, problem.search_query)
        guarded = any(problem.family in m.tags for m in recalled)
        code = problem.guarded_code if guarded else problem.naive_code
        reasoning = ("Recalled shared lesson: " + recalled[0].text
                     if guarded else
                     "No shared memory consulted; writing first version.")
        self.store.conversation_add_message(cid, self.name, code,
                                            reasoning=reasoning)
        results = run_tests(problem, code)
        passed = all(r["passed"] for r in results)
        self.store.artifact_put(
            f"solution/{problem.id}/{'memory' if use_memory else 'fresh'}.py",
            code)
        return {"problem": problem.id, "used_memory": use_memory,
                "recalled": [m.text for m in recalled], "gate": gate,
                "passed": passed, "results": results}


class ModelBackedSolver(Solver):
    """Solver variant where a model writes the code.

    `code_generator` is any callable prompt -> code string (an LLM
    client in production, a stub in tests). The memory contract is
    identical to the deterministic Solver: recall first, put the
    recalled lessons in the prompt, record trace + artifact. With no
    generator configured it falls back to the deterministic choice,
    so the demo still runs with no paid model.
    """

    name = "model-solver"

    def __init__(self, store, code_generator=None):
        super().__init__(store)
        self.code_generator = code_generator

    def build_prompt(self, problem: Problem, recalled) -> str:
        sig = problem.guarded_code.splitlines()[0]
        ex_args, ex_out = problem.tests[0]
        lines = [f"Problem: {problem.title}", problem.statement,
                 f"Write exactly this function: {sig}",
                 f"Example: solve{ex_args} == {ex_out!r}"]
        if recalled:
            lines.append("A possibly relevant lesson from your team's "
                         "memory. Apply it only if it matches this "
                         "problem's exact conditions; if the statement "
                         "specifies different rules, follow the statement "
                         "and ignore the lesson:")
            lines += [f"- {m.text}" for m in recalled]
        return "\n".join(lines)

    def attempt(self, problem: Problem, *, use_memory: bool) -> dict:
        if self.code_generator is None:
            return super().attempt(problem, use_memory=use_memory)
        cid = self.store.conversation_create(f"{self.name}: {problem.title}")
        recalled, gate = (relevance_gate(self.store, problem.search_query)
                          if use_memory else ([], None))
        prompt = self.build_prompt(problem, recalled)
        code = self.code_generator(prompt)
        self.store.conversation_add_message(
            cid, self.name, code,
            reasoning=("Prompt carried %d recalled lesson(s)." % len(recalled)))
        results = run_tests(problem, code)
        self.store.artifact_put(
            f"solution/{problem.id}/model-{'memory' if use_memory else 'fresh'}.py",
            code)
        return {"problem": problem.id, "used_memory": use_memory,
                "recalled": [m.text for m in recalled], "gate": gate,
                "prompt": prompt,
                "passed": all(r["passed"] for r in results),
                "results": results}


class Reviewer:
    name = "reviewer"

    def __init__(self, store: LocalMemoryStore):
        self.store = store

    def review_failure(self, problem: Problem, attempt: dict) -> int:
        """Turn a failed attempt into a promoted shared lesson."""
        failed = [r for r in attempt["results"] if not r["passed"]]
        assert failed, "reviewer only runs on failures"
        cid = self.store.conversation_create(f"{self.name}: {problem.title}")
        note = (f"Failed {problem.id}: {len(failed)} test(s), e.g. "
                f"expected {failed[0]['expected']}, got {failed[0]['got']}.")
        self.store.conversation_add_message(
            cid, self.name, note,
            reasoning="Root cause is a family-level edge case, not a typo; "
                      "promote it so every agent inherits the fix.")
        mid = self.store.memory_add(LESSONS[problem.family],
                                    tags=(problem.family,),
                                    owner=self.name)
        self.store.memory_promote(mid)
        return mid


class Coach:
    name = "coach"

    def __init__(self, store: LocalMemoryStore):
        self.store = store

    def upsolve_plan(self) -> list[str]:
        plan = []
        seen = set()
        for m in self.store.memories:
            if m.shared and m.tags[0] not in seen:
                seen.add(m.tags[0])
                plan.append(f"Weak tag {m.tags[0]}: queue 2 same-family "
                            f"problems this week. Lesson: {m.text}")
        for doc in self.store.knowledgebase_search("upsolve routine"):
            plan.append(f"Routine ({doc['title']}): {doc['body']}")
        return plan


def seed_knowledge(store: LocalMemoryStore) -> None:
    for title, body in KB_DOCS:
        store.knowledgebase_upload_document(title, body)
