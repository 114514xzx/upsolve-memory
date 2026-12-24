#!/usr/bin/env python3
"""Private-convention expansion + model-extracted lessons.
Protocol: PRIVATE_EVAL.md expansion section (pre-registered 2026-12-24
before run). 12 new families: session A train, Reviewer model extracts
a lesson from statement+code+first failing test, session B transfer
off vs on+gate (templated store) vs on+gate (extracted store)."""
import datetime, os, json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, ".")
from upsolve_memory.agents import relevance_gate
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.private_problems import PRIVATE, PRIVATE_V2
from upsolve_memory.problems import LESSONS, run_tests

MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"
HELPER = os.environ.get("NEBIUS_CHAT_HELPER", str(Path.home() / "workspace/custom-connectors/custom.nebius-token-factory/bin/chat.py"))
usage = {"prompt_tokens": 0, "completion_tokens": 0, "calls": 0}

def generate(prompt, suffix="\nReturn ONLY Python code, no explanation."):
    payload = {"model": MODEL, "temperature": 0, "max_tokens": 1200,
               "messages": [{"role": "user", "content": prompt + suffix}]}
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
            return text.strip()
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
    results = run_tests(problem, code)
    return code, results, all(r["passed"] for r in results)

def extract_lesson(train, code, results):
    failing = next((r for r in results if not r["passed"]), None)
    verdict = (f"First failing test: input={failing['args']!r} "
               f"expected={failing['expected']!r} got={failing['got']!r}"
               if failing else
               "All tests passed; verdicts: " +
               "; ".join(f"input={r['args']!r} expected={r['expected']!r}"
                         for r in results))
    prompt = (
        "You are the Reviewer for a coding club. A Solver attempted a "
        "problem governed by an unstated club house convention.\n"
        f"Problem: {train.title}\n{train.statement}\n"
        f"Solver code:\n{code}\n{verdict}\n"
        "Infer the club convention and write ONE lesson sentence for "
        "shared memory, starting with 'Club convention:', stating the "
        "rule precisely enough that a future Solver can apply it to a "
        "different problem. No code.")
    text = generate(prompt, suffix="\nReturn ONLY the one lesson sentence.")
    return " ".join(text.split()), failing is None

def make_store(lessons_by_family):
    store = LocalMemoryStore()
    for fam, text in LESSONS.items():
        store.memory_promote(store.memory_add(text, tags=(fam,), owner="reviewer"))
    for fam, text in lessons_by_family.items():
        store.memory_promote(store.memory_add(text, tags=(fam,), owner="reviewer"))
    return store

rows = []
extracted = {}
for family, (lesson, train, transfer) in PRIVATE_V2.items():
    code, results, train_pass = attempt(train, [])
    ext, no_failure = extract_lesson(train, code, results)
    extracted[family] = ext
    rows.append({"family": family, "train_pass": train_pass,
                 "extracted_lesson": ext,
                 "extraction_without_failure": no_failure})
    print(rows[-1], usage, flush=True)

templated = {f: l for f, (l, _, _) in PRIVATE.items()}
templated.update({f: l for f, (l, _, _) in PRIVATE_V2.items()})
extracted_store_lessons = {f: l for f, (l, _, _) in PRIVATE.items()}
extracted_store_lessons.update(extracted)
store_t = make_store(templated)
store_e = make_store(extracted_store_lessons)

def save():
    cost = usage["prompt_tokens"] / 1e6 * 0.10 + usage["completion_tokens"] / 1e6 * 0.30
    doc = {"model": MODEL, "provider": "Nebius Token Factory",
           "date": datetime.date.today().isoformat(),
           "protocol": "PRIVATE_EVAL.md expansion pre-registered 2026-12-24",
           "n": len(rows),
           "train_pass": sum(r["train_pass"] for r in rows),
           "off_pass": sum(r.get("memory_off", False) for r in rows),
           "on_templated_pass": sum(r.get("memory_on_templated", False) for r in rows),
           "on_extracted_pass": sum(r.get("memory_on_extracted", False) for r in rows),
           "gate_templated_correct": sum(
               r.get("recalled_templated") == r["family"] for r in rows),
           "gate_extracted_correct": sum(
               r.get("recalled_extracted") == r["family"] for r in rows),
           "usage": usage, "est_cost_usd": round(cost, 4), "rows": rows}
    json.dump(doc, open("private_eval_v2_results.json", "w"), indent=2)
    return doc

for row, (family, (lesson, train, transfer)) in zip(rows, PRIVATE_V2.items()):
    _, _, row["memory_off"] = attempt(transfer, [])
    for label, store in (("templated", store_t), ("extracted", store_e)):
        recalled, gate = relevance_gate(store, transfer.search_query)
        row[f"gate_{label}"] = gate
        row[f"recalled_{label}"] = recalled[0].tags[0] if recalled else None
        _, _, row[f"memory_on_{label}"] = attempt(transfer, recalled)
    print(row, usage, flush=True)
    doc = save()

print(json.dumps({k: v for k, v in doc.items() if k != "rows"}, indent=2))
