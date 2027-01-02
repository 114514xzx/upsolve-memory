#!/usr/bin/env python3
"""Offline submission-readiness check for the ContextCon entry.

Verifies, with zero network / Cloud calls:
  1. every required submission artifact exists and is non-empty;
  2. headline + real-model numbers in README / SUBMISSION /
     PRESENTATION / SUBMISSION_FORM / demo.html match a fresh
     benchmark run and the recorded *_results.json files, incl. the
     negative extraction v3 (no stale claims);
  3. documented test count matches the actual number of tests;
  4. no secrets, personal emails, datapack ids, or hardcoded
     /home/hatch paths in publishable files (.py/.md/.html/.json/.srt);
  5. demo.html is self-contained (no external resources);
  6. live repo/demo/video links present in SUBMISSION_FORM;
  7. narration timing still fits the <5:00 window;
  8. judge navigation: demo.html links back to repo / video /
     presentation / README, its relative targets exist in the repo
     (so the GitHub Pages copies resolve), the canonical URLs agree
     across README / SUBMISSION_FORM / demo.html, and the mistyped
     handle xzx114514 appears in no judge-facing doc;
  9. binary deliverables are intact, not just present: demo.mp4
     parses (mvhd) and runs <5:00, PRESENTATION.pdf has 11 pages,
     and demo.srt cues are monotonic and end within the video;
 10. build_presentation.py (the PDF's source) carries the headline
     numbers, so a rebuilt deck cannot silently drift from the docs;
 11. the short-tagline fallback in SUBMISSION_FORM stays <=140 chars,
     so a capped form field cannot truncate it at paste time.

Exit code 0 = ready except for the human-gated final HackerEarth
submit, which this script deliberately does not perform.
"""
from __future__ import annotations

import json
import re
import struct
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
    "private_eval_v2_results.json", "private_eval_v3_results.json",
    "run_private_eval_v3_nebius.py", "CF_CASE_STUDY.md",
    "cloud_evidence.json", "build_demo_page.py",
    "build_presentation.py", "build_demo_video.py", "make_subtitles.py",
]
NUMBER_DOCS = ["README.md", "SUBMISSION.md", "PRESENTATION.md",
               "SUBMISSION_FORM.md"]
SECRET_PATTERNS = [
    r"mko_tkn_[A-Za-z0-9]", r"[\w.+-]+@gmail\.com", r"[\w.+-]+@memki\.cn",
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    r"BEGIN (RSA |EC )?PRIVATE KEY",
]
STALE_CLAIMS = ["12 of 20", "newest 8 seed", "seed next", "pending upload",
                "8 families", "12 families", "16 families", "23 tests",
                "25 tests", "27 tests", "34 tests", "37 tests",
                "39 tests", "42 tests",
                "all 20 lessons are added, promoted and recall-verified",
                "isolates exactly", "re-measures with",
                "production recall runs on Meko's server-side hybrid "
                "search, verified live"]
# Files allowed to quote a stale/overstated claim while flagging it as
# superseded (DEMO_SCRIPT/NARRATION headers + SUBMISSION to-do). The
# shipped film's own wording lives in demo.srt/build_demo_video.py and
# is tracked as an open re-cut decision in SUBMISSION.md.
STALE_EXEMPT = {"DEMO_SCRIPT.md", "NARRATION.md", "SUBMISSION.md"}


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
        if doc not in STALE_EXEMPT:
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
        v3 = json.loads((ROOT / "private_eval_v3_results.json").read_text())
        needles += [f"{v3['on_extracted_v3_pass']}/{v3['n']}",
                    f"{v3['train_verification_pass']}/{v3['n']}",
                    f"{v3['gate_extracted_v3_correct']}/{v3['n']}"]
        for doc in ["README.md", "PRESENTATION.md", "SUBMISSION_FORM.md"]:
            text = (ROOT / doc).read_text(encoding="utf-8")
            for needle in needles:
                if needle not in text:
                    failures.append(f"{doc}: real-model number missing: {needle!r}")
        # demo.html must carry the same honest real-model section.
        demo_text = (ROOT / "demo.html").read_text(encoding="utf-8")
        demo_needles = [
            f"{priv['off_pass'] + priv2['off_pass']}/24",
            f"{priv['on_pass'] + priv2['on_templated_pass']}/24",
            f"{priv2['on_extracted_pass']}/{priv2['n']}",
            f"{v3['on_extracted_v3_pass']}/{v3['n']}",
            f"{lfm_hard['off_pass']}/{lfm_hard['n']}",
            f"{lfm_hard['on_pass']}/{lfm_hard['n']}",
            f"{gate['on_gate_pass']}/{gate['n']}",
            "Real-model results",
        ]
        for needle in demo_needles:
            if needle not in demo_text:
                failures.append(f"demo.html: real-model number missing: {needle!r}")
        # Documented test count must match the actual test count.
        n_tests = sum(len(re.findall(r"^\s*def test",
                                     f.read_text(encoding="utf-8"),
                                     flags=re.M))
                      for f in sorted((ROOT / "tests").glob("test_*.py")))
        for doc in NUMBER_DOCS + ["demo.html"]:
            text = (ROOT / doc).read_text(encoding="utf-8")
            if f"{n_tests} tests" not in text and \
                    f"{n_tests} unit tests" not in text:
                failures.append(
                    f"{doc}: test count missing/stale (actual {n_tests})")
            for m in re.finditer(r"\b(\d+) (?:unit )?tests\b", text):
                if int(m.group(1)) != n_tests:
                    failures.append(
                        f"{doc}: stale test count {m.group(0)!r} "
                        f"(actual {n_tests})")
        pro = ROOT / "hard_eval_nebius_pro_results.json"
        if pro.is_file():
            d = json.loads(pro.read_text())
            if d.get("n", 0) < 16 and d.get("complete") is not False:
                failures.append("hard_eval_nebius_pro_results.json: partial "
                                "run not marked complete=false")
    except Exception as e:  # result files unreadable = not ready
        failures.append(f"real-model result check failed: {e}")

    # Raw Cloud/pipeline reports are gitignored and never published;
    # everything else publishable is scanned, json/srt included.
    gitignored = {"cloud_seed_report.json", "cloud_smoke_report.json",
                  "pipeline_report.json"}
    publishable = [p for p in ROOT.rglob("*")
                   if p.is_file() and "__pycache__" not in p.parts
                   and ".git" not in p.parts
                   and p.suffix in {".py", ".md", ".html", ".json", ".srt"}
                   and p.name != "check_submission.py"
                   and p.name not in gitignored]
    for p in publishable:
        text = p.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if re.search(pat, text):
                failures.append(f"secret-like pattern {pat!r} in {p.name}")
        if "/home/hatch" in text:
            failures.append(
                f"hardcoded /home/hatch path in {p.name} "
                "(use an env var with a Path.home() default)")

    demo = (ROOT / "demo.html").read_text(encoding="utf-8")
    # Self-contained = loads nothing external; plain <a href> navigation
    # links (repo/README) are fine and help judges landing on the page.
    if re.search(r'(src\s*=\s*"https?://|<link[^>]+href\s*=\s*"https?://)',
                 demo):
        failures.append("demo.html loads external resources")

    pdf = (ROOT / "PRESENTATION.pdf").read_bytes()
    if not pdf.startswith(b"%PDF"):
        failures.append("PRESENTATION.pdf is not a PDF")
    n_pages = len(re.findall(rb"/Type\s*/Page(?![s])", pdf))
    if n_pages != 11:
        failures.append(
            f"PRESENTATION.pdf page count {n_pages} != 11 (truncated?)")

    # Binary deliverables: parse the mp4 mvhd box for the real
    # duration (stdlib only, no ffprobe on a judge's machine) and
    # keep the subtitles inside it.
    video_seconds = None
    mp4 = (ROOT / "demo.mp4").read_bytes()
    i = mp4.find(b"mvhd")
    if i < 0:
        failures.append("demo.mp4 has no mvhd box (corrupt/truncated?)")
    else:
        try:
            if mp4[i + 4] == 1:  # version 1: 64-bit times
                timescale, duration = struct.unpack(
                    ">IQ", mp4[i + 24:i + 36])
            else:
                timescale, duration = struct.unpack(
                    ">II", mp4[i + 16:i + 24])
            video_seconds = duration / timescale
        except Exception as e:
            failures.append(f"demo.mp4 mvhd parse failed: {e}")
    if video_seconds is not None:
        if not 60 < video_seconds < 300:
            failures.append(
                f"demo.mp4 duration {video_seconds:.1f}s outside "
                "the 1:00-5:00 window")
        srt = (ROOT / "demo.srt").read_text(encoding="utf-8")
        ends = [int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
                for h, m, s, ms in re.findall(
                    r"--> (\d+):(\d+):(\d+),(\d+)", srt)]
        if not ends:
            failures.append("demo.srt has no cues")
        elif ends != sorted(ends):
            failures.append("demo.srt cue end times not monotonic")
        elif ends[-1] > video_seconds + 0.05:
            failures.append(
                f"demo.srt last cue ends {ends[-1]:.2f}s, after the "
                f"video ends ({video_seconds:.2f}s)")

    narration = subprocess.run(
        [sys.executable, "check_narration.py"], cwd=ROOT,
        capture_output=True, text=True)
    if narration.returncode != 0:
        failures.append("check_narration.py failed:\n" + narration.stdout)

    form = (ROOT / "SUBMISSION_FORM.md").read_text(encoding="utf-8")
    for link in ["https://github.com/114514xzx/upsolve-memory",
                 "https://114514xzx.github.io/upsolve-memory/demo.html",
                 "https://github.com/114514xzx/upsolve-memory/blob/main/demo.mp4",
                 "https://github.com/114514xzx/upsolve-memory/blob/main/PRESENTATION.pdf",
                 "https://github.com/114514xzx/upsolve-memory/blob/main/demo.srt",
                 "https://raw.githubusercontent.com/114514xzx/upsolve-memory/main/demo.mp4"]:
        if link not in form:
            failures.append(f"SUBMISSION_FORM.md missing live link: {link}")

    # Short-tagline fallback must fit a 140-char capped field.
    m = re.search(r"Short tagline fallback[^\n]*\n(.+)", form)
    if not m:
        failures.append("SUBMISSION_FORM.md missing short tagline fallback")
    elif len(m.group(1).strip()) > 140:
        failures.append(
            f"short tagline fallback is {len(m.group(1).strip())} chars "
            "(>140 cap)")

    # Judge navigation from the hosted demo page: every nav anchor must
    # be present, relative targets must exist beside demo.html (Pages
    # serves them from the same repo root), and no judge-facing doc
    # may carry the mistyped GitHub handle.
    repo_url = "https://github.com/114514xzx/upsolve-memory"
    for anchor in [f'href="{repo_url}"', 'href="demo.mp4"',
                   'href="PRESENTATION.pdf"',
                   f'href="{repo_url}/blob/main/README.md"']:
        if anchor not in demo:
            failures.append(f"demo.html missing judge nav link: {anchor}")
    for target in ["demo.mp4", "PRESENTATION.pdf"]:
        if not (ROOT / target).is_file():
            failures.append(f"demo.html nav target missing in repo: {target}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for link in [repo_url,
                 "https://114514xzx.github.io/upsolve-memory/demo.html"]:
        if link not in readme:
            failures.append(f"README.md missing canonical link: {link}")
    for doc in NUMBER_DOCS + ["demo.html"]:
        if "xzx114514" in (ROOT / doc).read_text(encoding="utf-8"):
            failures.append(f"{doc}: mistyped handle xzx114514 present")

    # PDF source numbers: PRESENTATION.pdf is built from
    # build_presentation.py, so its headline strings must match docs.
    builder = (ROOT / "build_presentation.py").read_text(encoding="utf-8")
    for needle in ["0/20", "20/20", "17/20", "3/24", "19/24",
                   "3/12", "1/12", "44 tests"]:
        if needle not in builder:
            failures.append(
                f"build_presentation.py missing headline number: {needle}")

    if failures:
        print("NOT READY:")
        for f in failures:
            print(" -", f)
        return 1
    print(f"READY (offline checks): {n} families, transfer 0/20 -> 20/20, "
          f"slice ~{round(bench['mean_slice_tokens'])} vs full "
          f"~{round(bench['mean_full_context_tokens'])} tokens, {len(REQUIRED)} artifacts "
          "present, real-model numbers (incl. negative v3) in docs+demo, "
          "test count matches, no secrets/stale claims/hardcoded paths, "
          "demo self-contained, live links + judge nav present, "
          "narration fits <5:00, video/PDF/subtitles intact "
          f"({video_seconds:.1f}s video, 11-page PDF).")
    print("Still human-gated: fill + confirm HackerEarth form "
          "(internal target 2027-01-16 evening Beijing).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
