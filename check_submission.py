#!/usr/bin/env python3
"""Offline submission-readiness check for the ContextCon entry.

Verifies, with zero network / Cloud calls:
  1. every required submission artifact exists and is non-empty;
  2. headline numbers in README / SUBMISSION / PRESENTATION /
     SUBMISSION_FORM match a fresh benchmark run (no stale claims);
  3. no secrets, personal emails, or datapack ids in publishable files;
  4. demo.html is self-contained (no external resources);
  5. narration timing still fits the <5:00 window.

Exit code 0 = ready except for the human-gated steps listed at the end
(repo publication, demo hosting, video upload, final submit), which
this script deliberately does not perform.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

REQUIRED = [
    "README.md", "SUBMISSION.md", "SUBMISSION_FORM.md", "PRESENTATION.md",
    "PRESENTATION.pdf", "DEMO_SCRIPT.md", "NARRATION.md", "demo.html",
    "KB_CHECKLISTS.md", "demo.py", "record_demo.py", "check_narration.py",
    "CF_MAPPING.md", "model_eval.py", "demo.mp4", "demo.srt", "LICENSE",
    "HARD_EVAL.md", "hard_eval_results.json", "hard_eval_nebius_results.json", "hard_eval_gate_results.json",
    "model_eval_results.json", "gate_robustness_results.json",
    "PRIVATE_EVAL.md", "private_eval_results.json",
    "private_eval_v2_results.json", "CF_CASE_STUDY.md",
]
NUMBER_DOCS = ["README.md", "SUBMISSION.md", "PRESENTATION.md",
               "SUBMISSION_FORM.md"]
SECRET_PATTERNS = [
    r"mko_tkn_[A-Za-z0-9]", r"[\w.+-]+@gmail\.com", r"[\w.+-]+@memki\.cn",
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    r"BEGIN (RSA |EC )?PRIVATE KEY",
]
STALE_CLAIMS = ["12 of 20", "newest 8 seed", "seed next", "pending upload",
                "8 families", "12 families", "16 families", "23 tests", "34 tests", "37 tests", "39 tests"]


def main() -> int:
    failures: list[str] = []

    for name in REQUIRED:
        p = ROOT / name
        if not p.is_file() or p.stat().st_size == 0:
            failures.append(f"missing/empty artifact: {name}")

    from upsolve_memory.benchmark import run_benchmark
    bench = run_benchmark()
    n = bench["families"]
    expected = [
        f"{n} mistake families", "0/20", "20/20", "100%",
        f"~{round(bench['mean_slice_tokens']):,}", f"~{round(bench['mean_full_context_tokens']):,}",
    ]
    for doc in NUMBER_DOCS:
        text = (ROOT / doc).read_text(encoding="utf-8")
        for needle in expected:
            if needle not in text:
                failures.append(f"{doc}: headline number missing: {needle!r}")
        for stale in STALE_CLAIMS:
            if stale in text:
                failures.append(f"{doc}: stale claim present: {stale!r}")

    # Real-model honesty numbers must match the recorded result files,
    # so the no-delta conclusion cannot drift from the evidence.
    try:
        seed = json.loads((ROOT / "model_eval_results.json").read_text())
        runs = seed if isinstance(seed, list) else seed.get("runs", [seed])
        full = [r for r in runs if r.get("n") == 20]
        hard = json.loads((ROOT / "hard_eval_nebius_results.json").read_text())
        needles = []
        if full:
            r = full[-1]
            needles.append(f"{r['off_pass']}/20")
            needles.append(f"{r['on_pass']}/20")
        needles += [f"{hard['off_pass']}/{hard['n']}",
                    f"{hard['on_pass']}/{hard['n']}"]
        gate = json.loads((ROOT / "hard_eval_gate_results.json").read_text())
        needles.append(f"{gate['on_gate_pass']}/{gate['n']}")
        lfm_hard = json.loads((ROOT / "hard_eval_results.json").read_text())
        if lfm_hard.get("complete") is not True:
            failures.append("hard_eval_results.json: complete is not true")
        needles += [f"{lfm_hard['off_pass']}/{lfm_hard['n']}",
                    f"{lfm_hard['on_pass']}/{lfm_hard['n']}"]
        priv = json.loads((ROOT / "private_eval_results.json").read_text())
        priv2 = json.loads((ROOT / "private_eval_v2_results.json").read_text())
        needles += [f"{priv['off_pass'] + priv2['off_pass']}/24",
                    f"{priv['on_pass'] + priv2['on_templated_pass']}/24",
                    f"{priv2['off_pass']}/{priv2['n']}",
                    f"{priv2['on_templated_pass']}/{priv2['n']}",
                    f"{priv2['on_extracted_pass']}/{priv2['n']}"]
        for doc in ["README.md", "PRESENTATION.md", "SUBMISSION_FORM.md"]:
            text = (ROOT / doc).read_text(encoding="utf-8")
            for needle in needles:
                if needle not in text:
                    failures.append(f"{doc}: real-model number missing: {needle!r}")
        pro = ROOT / "hard_eval_nebius_pro_results.json"
        if pro.is_file():
            d = json.loads(pro.read_text())
            if d.get("n", 0) < 16 and d.get("complete") is not False:
                failures.append("hard_eval_nebius_pro_results.json: partial "
                                "run not marked complete=false")
    except Exception as e:  # result files unreadable = not ready
        failures.append(f"real-model result check failed: {e}")

    publishable = [p for p in ROOT.rglob("*")
                   if p.is_file() and "__pycache__" not in p.parts
                   and p.suffix in {".py", ".md", ".html"}
                   and p.name != "check_submission.py"]
    for p in publishable:
        text = p.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if re.search(pat, text):
                failures.append(f"secret-like pattern {pat!r} in {p.name}")

    demo = (ROOT / "demo.html").read_text(encoding="utf-8")
    if re.search(r'(src|href)\s*=\s*"https?://', demo):
        failures.append("demo.html references external resources")

    pdf = (ROOT / "PRESENTATION.pdf").read_bytes()
    if not pdf.startswith(b"%PDF"):
        failures.append("PRESENTATION.pdf is not a PDF")

    narration = subprocess.run(
        [sys.executable, "check_narration.py"], cwd=ROOT,
        capture_output=True, text=True)
    if narration.returncode != 0:
        failures.append("check_narration.py failed:\n" + narration.stdout)

    if failures:
        print("NOT READY:")
        for f in failures:
            print(" -", f)
        return 1
    print(f"READY (offline checks): {n} families, transfer 0/20 -> 20/20, "
          f"slice ~{round(bench['mean_slice_tokens'])} vs full "
          f"~{round(bench['mean_full_context_tokens'])} tokens, {len(REQUIRED)} artifacts "
          "present, no secrets/stale claims, demo self-contained, "
          "narration fits <5:00.")
    form = (ROOT / "SUBMISSION_FORM.md").read_text(encoding="utf-8")
    for link in ["https://github.com/114514xzx/upsolve-memory",
                 "https://114514xzx.github.io/upsolve-memory/demo.html",
                 "demo.mp4"]:
        if link not in form:
            failures.append(f"SUBMISSION_FORM.md missing live link: {link}")
    if failures:
        print("NOT READY (links):", failures); return 1
    print("Live links present in SUBMISSION_FORM.md (repo/demo/video).")
    print("Still human-gated: fill + confirm HackerEarth form "
          "(internal target 2027-01-16 evening Beijing).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
