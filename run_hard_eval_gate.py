#!/usr/bin/env python3
"""Qwen3-30B hard 16, memory on + relevance gate (HARD_EVAL.md)."""
import datetime, os, json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, ".")
from upsolve_memory.agents import ModelBackedSolver, Reviewer
from upsolve_memory.hard_problems import HARD_FAMILIES
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.problems import FAMILIES
MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"
HELPER = os.environ.get("NEBIUS_CHAT_HELPER", str(Path.home() / "workspace/custom-connectors/custom.nebius-token-factory/bin/chat.py"))
usage = {"prompt_tokens": 0, "completion_tokens": 0, "calls": 0}
def generate(prompt):
    payload = {"model": MODEL, "temperature": 0, "max_tokens": 2000,
               "messages": [{"role": "user", "content": prompt + "\nReturn ONLY Python code, no explanation."}]}
    for _ in range(3):
        p = subprocess.run(["python3", HELPER], input=json.dumps(payload),
                           capture_output=True, text=True, timeout=300)
        try: data = json.loads(p.stdout)
        except Exception: print("bad", p.stdout[:300], file=sys.stderr); time.sleep(10); continue
        if "choices" in data:
            u = data.get("usage") or {}
            usage["prompt_tokens"] += u.get("prompt_tokens", 0)
            usage["completion_tokens"] += u.get("completion_tokens", 0)
            usage["calls"] += 1
            text = data["choices"][0]["message"]["content"] or ""
            if "```" in text: text = text.split("```")[1].removeprefix("python").strip()
            return text
        print("api error", json.dumps(data)[:400], file=sys.stderr); time.sleep(20)
    raise RuntimeError("model call failed")
rows = []
for family, hard in HARD_FAMILIES.items():
    train, _ = FAMILIES[family]; store = LocalMemoryStore()
    solver = ModelBackedSolver(store, code_generator=generate)
    det = ModelBackedSolver(store); att = det.attempt(train, use_memory=False)
    if not att["passed"]: Reviewer(store).review_failure(train, att)
    on = solver.attempt(hard, use_memory=True)
    row = {"family": family, "problem": hard.id,
           "memory_on_gate": on["passed"], "recalled": len(on["recalled"]),
           "gate": on["gate"]}
    rows.append(row); print(row, usage, flush=True)
    cost = usage["prompt_tokens"]/1e6*0.10 + usage["completion_tokens"]/1e6*0.30
    doc = {"model": MODEL, "provider": "Nebius Token Factory",
           "date": datetime.date.today().isoformat(),
           "protocol": "HARD_EVAL.md relevance-gate section",
           "baseline": {"memory_off": "15/16", "memory_on_ungated": "14/16",
                        "source": "hard_eval_nebius_results.json"},
           "n": len(rows), "on_gate_pass": sum(r["memory_on_gate"] for r in rows),
           "usage": usage, "est_cost_usd": round(cost, 4), "rows": rows}
    json.dump(doc, open("hard_eval_gate_results.json", "w"), indent=2)
print(json.dumps({k: doc[k] for k in ("n", "on_gate_pass", "usage", "est_cost_usd")}))
