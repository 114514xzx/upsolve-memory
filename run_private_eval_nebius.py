#!/usr/bin/env python3
"""Private-convention cross-session eval. Protocol: PRIVATE_EVAL.md
(pre-registered before run). Phase 1 train attempts (session A),
Reviewer promotes templated convention lessons into one shared store
with the 20 textbook lessons as distractors; phase 2 stateless
transfer attempts memory off vs on+gate (session B). No example in
prompts (it would leak the convention)."""
import datetime, os, json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, ".")
from upsolve_memory.agents import relevance_gate
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.private_problems import PRIVATE
from upsolve_memory.problems import LESSONS, run_tests

MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"
HELPER = os.environ.get("NEBIUS_CHAT_HELPER", str(Path.home() / "workspace/custom-connectors/custom.nebius-token-factory/bin/chat.py"))
usage = {"prompt_tokens": 0, "completion_tokens": 0, "calls": 0}

def generate(prompt):
    payload = {"model": MODEL, "temperature": 0, "max_tokens": 1200,
               "messages": [{"role": "user", "content": prompt +
                             "\nReturn ONLY Python code, no explanation."}]}
    for attempt in range(3):
        p = subprocess.run(["python3", HELPER], input=json.dumps(payload),
                           capture_output=True, text=True, timeout=300)
        try:
            data = json.loads(p.stdout)
        except Exception:
            print("bad", p.stdout[:300], file=sys.stderr); time.sleep(10); continue
        if "choices" in data:
            u = data.get("usage") or {}
            usage["prompt_tokens"] += u.get("prompt_tokens", 0)
            usage["completion_tokens"] += u.get("completion_tokens", 0)
            usage["calls"] += 1
            text = data["choices"][0]["message"]["content"] or ""
            if "```" in text:
                text = text.split("```")[1].removeprefix("python").strip()
            return text
        print("api error", json.dumps(data)[:400], file=sys.stderr); time.sleep(20)
    raise RuntimeError("model call failed")

def prompt_for(problem, recalled):
    sig = problem.guarded_code.splitlines()[0]
    lines = [f"Problem: {problem.title}", problem.statement,
             f"Write exactly this function: {sig}"]
    if recalled:
        lines.append("A possibly relevant lesson from your team's memory. "
                     "Apply it only if it matches this problem's exact "
                     "conditions; if the statement specifies different "
                     "rules, follow the statement and ignore the lesson:")
        lines += [f"- {m.text}" for m in recalled]
    return "\n".join(lines)

def attempt(problem, recalled):
    code = generate(prompt_for(problem, recalled))
    return all(r["passed"] for r in run_tests(problem, code))

store = LocalMemoryStore()
for fam, text in LESSONS.items():
    store.memory_promote(store.memory_add(text, tags=(fam,), owner="reviewer"))

rows = []
# Phase 1: session A training attempts, then promote convention lessons.
for family, (lesson, train, transfer) in PRIVATE.items():
    train_pass = attempt(train, [])
    store.memory_promote(store.memory_add(lesson, tags=(family,), owner="reviewer"))
    rows.append({"family": family, "train_pass": train_pass})
    print(rows[-1], usage, flush=True)

# Phase 2: session B transfer, off vs on+gate, stateless.
for row, (family, (lesson, train, transfer)) in zip(rows, PRIVATE.items()):
    row["memory_off"] = attempt(transfer, [])
    recalled, gate = relevance_gate(store, transfer.search_query)
    row["gate"] = gate
    row["recalled_family"] = recalled[0].tags[0] if recalled else None
    row["memory_on"] = attempt(transfer, recalled)
    print(row, usage, flush=True)
    cost = usage["prompt_tokens"] / 1e6 * 0.10 + usage["completion_tokens"] / 1e6 * 0.30
    doc = {"model": MODEL, "provider": "Nebius Token Factory",
           "date": datetime.date.today().isoformat(),
           "protocol": "PRIVATE_EVAL.md pre-registered",
           "n": len(rows),
           "train_pass": sum(r["train_pass"] for r in rows),
           "off_pass": sum(r.get("memory_off", False) for r in rows),
           "on_pass": sum(r.get("memory_on", False) for r in rows),
           "usage": usage, "est_cost_usd": round(cost, 4), "rows": rows}
    json.dump(doc, open("private_eval_results.json", "w"), indent=2)

print(json.dumps(doc, indent=2))
