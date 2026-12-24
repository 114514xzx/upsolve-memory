#!/usr/bin/env python3
"""Run model_eval with OpenRouter free model via Muse connector helper.

Checkpointing: rows are merged into model_eval_results.json after every
family, preserving earlier runs (e.g. the 2026-12-22 Nemotron run), so a
mid-run free-tier cap (50 req/day) never loses completed families.
20 families x (off, on) = 40 requests, inside the daily free cap.
"""
import datetime, json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, ".")
from model_eval import run
from upsolve_memory.problems import FAMILIES

MODEL = "liquid/lfm-3-1.7b:free"
HELPER = os.environ.get("OPENROUTER_CHAT_HELPER", str(Path.home() / "workspace/custom-connectors/custom.openrouter/bin/chat.py"))
RESULTS = "model_eval_results.json"


class DailyCapHit(RuntimeError):
    pass


def generate(prompt: str) -> str:
    payload = {"model": MODEL, "temperature": 0,
               "messages": [{"role": "user", "content": prompt +
                             "\nReturn ONLY Python code, no explanation."}]}
    for attempt in range(2):
        p = subprocess.run(["python3", HELPER], input=json.dumps(payload),
                           capture_output=True, text=True, timeout=300)
        try:
            data = json.loads(p.stdout)
        except Exception:
            print("bad output", p.stdout[:500], p.stderr[:500], file=sys.stderr)
            time.sleep(10); continue
        if "choices" in data:
            text = data["choices"][0]["message"]["content"] or ""
            if "```" in text:
                text = text.split("```")[1].removeprefix("python").strip()
            return text
        blob = json.dumps(data)
        print("api error", blob[:500], file=sys.stderr)
        if "free-models-per-day" in blob or "free model requests per day" in blob:
            raise DailyCapHit("OpenRouter free daily cap hit")
        time.sleep(30)
    raise RuntimeError("model call failed after retries")


def checkpoint(rows: list[dict], complete: bool) -> dict:
    today = datetime.date.today().isoformat()
    doc = {"date": today, "runs": []}
    if os.path.exists(RESULTS):
        with open(RESULTS) as f:
            old = json.load(f)
        if isinstance(old, dict) and isinstance(old.get("runs"), list):
            doc = old
    doc["date"] = today
    entry = {"model": MODEL, "date": today, "n": len(rows),
             "off_pass": sum(r["memory_off"] for r in rows),
             "on_pass": sum(r["memory_on"] for r in rows),
             "complete": complete, "rows": rows}
    # Replace only this model's same-day entry; keep all earlier runs.
    doc["runs"] = [r for r in doc["runs"]
                   if not (r.get("model") == MODEL and r.get("date") == today)]
    doc["runs"].append(entry)
    with open(RESULTS, "w") as f:
        json.dump(doc, f, indent=2)
    return entry


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    families = list(FAMILIES)[:n]
    rows: list[dict] = []
    try:
        for family in families:
            rows.extend(run([family], generate))
            checkpoint(rows, complete=len(rows) == len(families))
    except DailyCapHit as e:
        entry = checkpoint(rows, complete=False)
        print(f"STOPPED: {e}; checkpointed {len(rows)}/{len(families)} families")
        print(json.dumps(entry, indent=2))
        sys.exit(2)
    entry = checkpoint(rows, complete=True)
    print(json.dumps(entry, indent=2))
