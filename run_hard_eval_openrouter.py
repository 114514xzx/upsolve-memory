#!/usr/bin/env python3
"""Run the pre-registered hard transfer eval (see HARD_EVAL.md).

Usage: python3 run_hard_eval_openrouter.py [start] [count]
Defaults: first 4 families (8 requests, fits the 2026-12-23 remaining
OpenRouter free quota after the 40-request seed run). Rows merge into
hard_eval_results.json; stops immediately on the daily cap.
"""
import datetime
import json
import os
import sys

sys.path.insert(0, ".")
from run_model_eval_openrouter import DailyCapHit, MODEL, generate
from upsolve_memory.agents import ModelBackedSolver, Reviewer
from upsolve_memory.hard_problems import HARD_FAMILIES
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.problems import FAMILIES

RESULTS = "hard_eval_results.json"


def run_family(family: str) -> dict:
    train, _ = FAMILIES[family]
    hard = HARD_FAMILIES[family]
    store = LocalMemoryStore()
    solver = ModelBackedSolver(store, code_generator=generate)
    off = solver.attempt(hard, use_memory=False)
    det = ModelBackedSolver(store)
    attempt = det.attempt(train, use_memory=False)
    if not attempt["passed"]:
        Reviewer(store).review_failure(train, attempt)
    on = solver.attempt(hard, use_memory=True)
    row = {"family": family, "problem": hard.id,
           "memory_off": off["passed"], "memory_on": on["passed"],
           "recalled": len(on["recalled"])}
    print(f"{family}: off={off['passed']} on={on['passed']} "
          f"recalled={len(on['recalled'])}", flush=True)
    return row


def checkpoint(rows: list[dict]) -> dict:
    doc = {"model": MODEL, "protocol": "HARD_EVAL.md", "rows": []}
    if os.path.exists(RESULTS):
        with open(RESULTS) as f:
            doc = json.load(f)
    by_family = {r["family"]: r for r in doc.get("rows", [])}
    for r in rows:
        by_family[r["family"]] = r
    doc["rows"] = [by_family[f] for f in HARD_FAMILIES if f in by_family]
    today = datetime.date.today().isoformat()
    dates = doc.get("dates") or ([doc["date"]] if doc.get("date") else [])
    if today not in dates:
        dates.append(today)
    doc["dates"] = dates
    doc["date"] = today
    doc["n"] = len(doc["rows"])
    doc["off_pass"] = sum(r["memory_off"] for r in doc["rows"])
    doc["on_pass"] = sum(r["memory_on"] for r in doc["rows"])
    # Pre-registered OpenRouter protocol covers the first 8 families;
    # HARD_FAMILIES later grew to 16 for the Nebius runs.
    protocol = list(HARD_FAMILIES)[:8]
    doc["complete"] = all(f in by_family for f in protocol)
    with open(RESULTS, "w") as f:
        json.dump(doc, f, indent=2)
    return doc


if __name__ == "__main__":
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    families = list(HARD_FAMILIES)[start:start + count]
    rows = []
    try:
        for family in families:
            rows.append(run_family(family))
            checkpoint(rows)
    except DailyCapHit as e:
        print(f"STOPPED: {e}; checkpointed {len(rows)} families")
        print(json.dumps(checkpoint(rows), indent=2))
        sys.exit(2)
    print(json.dumps(checkpoint(rows), indent=2))
