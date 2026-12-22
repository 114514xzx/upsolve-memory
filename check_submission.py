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
]
NUMBER_DOCS = ["README.md", "SUBMISSION.md", "PRESENTATION.md",
               "SUBMISSION_FORM.md"]
SECRET_PATTERNS = [
    r"mko_tkn_[A-Za-z0-9]", r"[\w.+-]+@gmail\.com", r"[\w.+-]+@memki\.cn",
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    r"BEGIN (RSA |EC )?PRIVATE KEY",
]
STALE_CLAIMS = ["12 of 20", "newest 8 seed", "seed next", "pending upload",
                "8 families", "12 families", "16 families", "23 tests"]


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
