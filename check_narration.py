#!/usr/bin/env python3
"""Validate NARRATION.md timing against record_demo.py segments.

Parses each `## M:SS-M:SS` section's quoted spoken text, counts words,
and checks speech at 150 wpm fits inside the segment window with at
least 25% headroom for terminal output/pauses. Total must be < 5:00.
Exit 1 on any overflow so recording never starts from a stale script.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WPM = 150
HEADROOM = 0.25


def parse(text: str) -> list[dict]:
    sections = []
    for m in re.finditer(
            r"^## (\d+):(\d\d)[–-](\d+):(\d\d) (.+?)\n(.*?)(?=^## |\Z)",
            text, re.M | re.S):
        start = int(m.group(1)) * 60 + int(m.group(2))
        end = int(m.group(3)) * 60 + int(m.group(4))
        spoken = " ".join(re.findall(r'"([^"]+)"', m.group(6), re.S))
        words = len(spoken.split())
        sections.append({"title": m.group(5).strip(), "start": start,
                         "end": end, "words": words,
                         "speech_secs": words / WPM * 60})
    return sections


def main() -> int:
    sections = parse((HERE / "NARRATION.md").read_text())
    assert sections, "no narration sections parsed"
    ok = True
    total_words = sum(s["words"] for s in sections)
    for s in sections:
        window = s["end"] - s["start"]
        fits = s["speech_secs"] <= window * (1 - HEADROOM)
        ok &= fits
        print(f"{s['title']}: {s['words']} words, "
              f"~{s['speech_secs']:.0f}s speech in {window}s window "
              f"({'OK' if fits else 'OVERFLOW'})")
    total_speech = total_words / WPM * 60
    print(f"total: {total_words} words, ~{total_speech:.0f}s speech, "
          f"video window {sections[-1]['end']}s (limit 300s)")
    ok &= sections[-1]["end"] <= 300
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
