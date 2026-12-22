#!/usr/bin/env python3
"""Real-model evaluation harness for ModelBackedSolver.

Design (the anti-circularity run): for N families, a real model writes
code for the transfer problem twice — memory off (no lesson in prompt)
and memory on (recalled shared lesson in prompt) — same model, same
temperature, tests are the seed family's hidden tests. This isolates
what shared memory adds on top of a real coder, which the deterministic
Solver cannot show.

Usage with any OpenAI-compatible endpoint (free tiers work):
  MODEL_API_BASE=https://api.example.com/v1 MODEL_API_KEY=... \
  MODEL_NAME=... python3 model_eval.py --families 5

With no endpoint configured it prints the protocol + empty results
table and exits 0 — it never fabricates numbers. As of 2026-12-22 no
free model endpoint was available to the build environment, so the
table below is honestly empty; headline numbers do not depend on it.
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.request

from upsolve_memory.agents import ModelBackedSolver, Reviewer
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.problems import FAMILIES


def make_generator():
    base, key, model = (os.environ.get("MODEL_API_BASE"),
                        os.environ.get("MODEL_API_KEY"),
                        os.environ.get("MODEL_NAME"))
    if not (base and key and model):
        return None

    def generate(prompt: str) -> str:
        req = urllib.request.Request(
            base.rstrip("/") + "/chat/completions",
            data=json.dumps({"model": model, "temperature": 0,
                             "messages": [{"role": "user",
                                           "content": prompt}]}).encode(),
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=120) as r:
            text = json.load(r)["choices"][0]["message"]["content"]
        # strip markdown fences if present
        if "```" in text:
            text = text.split("```")[1].removeprefix("python").strip()
        return text

    return generate


def run(families: list[str], generator) -> list[dict]:
    rows = []
    for family in families:
        train, transfer = FAMILIES[family]
        store = LocalMemoryStore()
        solver = ModelBackedSolver(store, code_generator=generator)
        off = solver.attempt(transfer, use_memory=False)
        # learn from the training failure, promote, retry transfer
        det = ModelBackedSolver(store)  # deterministic training attempt
        attempt = det.attempt(train, use_memory=False)
        if not attempt["passed"]:
            Reviewer(store).review_failure(train, attempt)
        on = solver.attempt(transfer, use_memory=True)
        rows.append({"family": family, "memory_off": off["passed"],
                     "memory_on": on["passed"]})
        print(f"{family}: off={off['passed']} on={on['passed']}")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", type=int, default=5)
    args = ap.parse_args()
    families = list(FAMILIES)[: args.families]
    gen = make_generator()
    if gen is None:
        print("No MODEL_API_BASE/MODEL_API_KEY/MODEL_NAME configured — "
              "protocol only, no numbers fabricated.")
        print(f"Would run {len(families)} families x (off, on): {families}")
        print("| family | memory off | memory on |\n|---|---|---|")
        for f in families:
            print(f"| {f} | _not run_ | _not run_ |")
        return 0
    rows = run(families, gen)
    print(json.dumps({"model": os.environ["MODEL_NAME"], "rows": rows},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
