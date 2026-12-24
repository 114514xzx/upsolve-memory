#!/usr/bin/env python3
"""Extraction-bottleneck ablation v3.
Protocol: PRIVATE_EVAL.md v3 section (pre-registered 2026-12-24 before
run). Same 12 PRIVATE_V2 families / transfer problems / gate / store
composition as v2's extracted store; only extraction changes:
(1) Reviewer sees ALL train verdicts, (2) lesson must contrast the
default convention with the club convention, (3) pre-promote
verification loop (Solver redoes train with the lesson; on failure the
Reviewer revises, at most 2 revisions). Transfer memory-on+gate only;
v2 off=1/12, templated=10/12, extracted=3/12 are the references.
Resume-safe: completed families/rows in the results file are never
redone (API-failure resume only, per pre-registration)."""
import datetime, json, os, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, ".")
from upsolve_memory.agents import relevance_gate
from upsolve_memory.memory_store import LocalMemoryStore
from upsolve_memory.private_problems import PRIVATE, PRIVATE_V2
from upsolve_memory.problems import LESSONS, run_tests

MODEL = "Qwen/Qwen3-30B-A3B-Instruct-2507"
HELPER = os.environ.get("NEBIUS_CHAT_HELPER", str(Path.home() / "workspace/custom-connectors/custom.nebius-token-factory/bin/chat.py"))
RESULTS = "private_eval_v3_results.json"
MAX_REVISIONS = 2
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

def verdict_lines(results):
    return "\n".join(
        f"- {'PASS' if r['passed'] else 'FAIL'}: input={r['args']!r} "
        f"expected={r['expected']!r} got={r['got']!r}" for r in results)

LESSON_INSTRUCTION = (
    "First identify the default (usual) convention the Solver's code "
    "implemented, and where the verdicts contradict that default. "
    "Then write ONE lesson sentence for shared memory, starting with "
    "'Club convention:', stating the club rule precisely enough that "
    "a future Solver can apply it to a different problem, and "
    "explicitly naming the default convention it replaces. No code.")

def extract_lesson(train, code, results):
    prompt = (
        "You are the Reviewer for a coding club. A Solver attempted a "
        "problem governed by an unstated club house convention.\n"
        f"Problem: {train.title}\n{train.statement}\n"
        f"Solver code:\n{code}\n"
        f"All test verdicts:\n{verdict_lines(results)}\n"
        + LESSON_INSTRUCTION)
    text = generate(prompt, suffix="\nReturn ONLY the one lesson sentence.")
    return " ".join(text.split())

def revise_lesson(train, code, results, prev_lesson, verif_code, verif_results):
    prompt = (
        "You are the Reviewer for a coding club. A Solver attempted a "
        "problem governed by an unstated club house convention, and "
        "your previous lesson about that convention failed verification: "
        "a Solver given only that lesson still failed the training "
        "problem. Revise the lesson so it states the true club "
        "convention.\n"
        f"Problem: {train.title}\n{train.statement}\n"
        f"Original Solver code:\n{code}\n"
        f"Original test verdicts:\n{verdict_lines(results)}\n"
        f"Your previous lesson: {prev_lesson}\n"
        f"Verification Solver code (written using your previous lesson):\n"
        f"{verif_code}\n"
        f"Verification test verdicts:\n{verdict_lines(verif_results)}\n"
        + LESSON_INSTRUCTION)
    text = generate(prompt, suffix="\nReturn ONLY the one lesson sentence.")
    return " ".join(text.split())

def make_store(lessons_by_family):
    store = LocalMemoryStore()
    for fam, text in LESSONS.items():
        store.memory_promote(store.memory_add(text, tags=(fam,), owner="reviewer"))
    for fam, text in lessons_by_family.items():
        store.memory_promote(store.memory_add(text, tags=(fam,), owner="reviewer"))
    return store

# --- resume state (completed work is never redone) ---
rows = []
if os.path.exists(RESULTS):
    prev = json.load(open(RESULTS))
    rows = prev.get("rows", [])
    usage.update(prev.get("usage", {}))
    print(f"resuming: {len(rows)} extraction rows on file", flush=True)
done = {r["family"] for r in rows}

def save():
    cost = usage["prompt_tokens"] / 1e6 * 0.10 + usage["completion_tokens"] / 1e6 * 0.30
    doc = {"model": MODEL, "provider": "Nebius Token Factory",
           "date": datetime.date.today().isoformat(),
           "protocol": "PRIVATE_EVAL.md v3 extraction ablation pre-registered 2026-12-24",
           "reference_v2": {"memory_off": 1, "on_templated": 10,
                            "on_extracted": 3, "gate_extracted_correct": 8},
           "n": len(rows),
           "train_pass": sum(r["train_pass"] for r in rows),
           "train_verification_pass": sum(
               r["train_verification_pass"] for r in rows),
           "revisions_total": sum(r["revisions"] for r in rows),
           "on_extracted_v3_pass": sum(
               r.get("memory_on_extracted_v3", False) for r in rows),
           "gate_extracted_v3_correct": sum(
               r.get("recalled_extracted_v3") == r["family"] for r in rows),
           "usage": usage, "est_cost_usd": round(cost, 4), "rows": rows}
    json.dump(doc, open(RESULTS, "w"), indent=2)
    return doc

# --- phase 1: session A train + extraction + verification loop ---
for family, (lesson, train, transfer) in PRIVATE_V2.items():
    if family in done:
        continue
    code, results, train_pass = attempt(train, [])
    no_failure = all(r["passed"] for r in results)
    versions = []
    current = extract_lesson(train, code, results)
    revisions = 0
    while True:
        vcode, vresults, vpass = attempt(
            train, [SimpleNamespace(text=current)])
        versions.append({
            "lesson": current,
            "verification_pass": vpass,
            "verification_verdicts": verdict_lines(vresults).splitlines()})
        print(family, f"version {len(versions)}",
              "verify", "PASS" if vpass else "FAIL", usage, flush=True)
        if vpass or revisions >= MAX_REVISIONS:
            break
        current = revise_lesson(train, code, results, current,
                                vcode, vresults)
        revisions += 1
    rows.append({"family": family, "train_pass": train_pass,
                 "extraction_without_failure": no_failure,
                 "train_verdicts": verdict_lines(results).splitlines(),
                 "lesson_versions": versions,
                 "revisions": revisions,
                 "train_verification_pass": versions[-1]["verification_pass"],
                 "extracted_lesson": current})
    print(rows[-1]["family"], "revisions", revisions,
          "final_verify", rows[-1]["train_verification_pass"], usage,
          flush=True)
    save()

# --- phase 2: transfer memory-on+gate against the v3 extracted store ---
# Same composition as v2 extracted store: 20 textbook (in make_store)
# + 12 original PRIVATE templated + 12 v3 extracted.
extracted = {r["family"]: r["extracted_lesson"] for r in rows}
store_lessons = {f: l for f, (l, _, _) in PRIVATE.items()}
store_lessons.update(extracted)
store = make_store(store_lessons)

by_family = {r["family"]: r for r in rows}
for family, (lesson, train, transfer) in PRIVATE_V2.items():
    row = by_family[family]
    if "memory_on_extracted_v3" in row:
        continue
    recalled, gate = relevance_gate(store, transfer.search_query)
    row["gate_extracted_v3"] = gate
    row["recalled_extracted_v3"] = recalled[0].tags[0] if recalled else None
    row["recalled_lesson_v3"] = recalled[0].text if recalled else None
    _, _, row["memory_on_extracted_v3"] = attempt(transfer, recalled)
    print(family, "gate", gate["decision"], "recalled",
          row["recalled_extracted_v3"], "transfer",
          row["memory_on_extracted_v3"], usage, flush=True)
    doc = save()

doc = save()
print(json.dumps({k: v for k, v in doc.items() if k != "rows"}, indent=2))
for r in rows:
    print(r["family"], "| revisions", r["revisions"],
          "| verify", r["train_verification_pass"],
          "| gate", r.get("gate_extracted_v3", {}).get("decision"),
          r.get("recalled_extracted_v3"),
          "| transfer", r.get("memory_on_extracted_v3"))
