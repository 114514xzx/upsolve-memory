#!/usr/bin/env python3
"""Generate SRT subtitles for the demo video from NARRATION.md.

Segment windows in NARRATION.md sum to the 5:00 budget; cue times
scale proportionally to the assembled video.  With no argument the
duration is read from demo.mp4's mvhd box, so the last cue cannot
overrun the film.  Each segment's sentences become cues spread evenly
across its scaled window.
Usage: python3 make_subtitles.py [video_seconds] > demo.srt
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def parse_segments() -> list[tuple[float, float, str]]:
    text = (HERE / "NARRATION.md").read_text()
    segments = []
    for m in re.finditer(
            r"## (\d+):(\d+)–(\d+):(\d+)[^\n]*\n\"(.*?)\"",
            text, re.S):
        start = int(m.group(1)) * 60 + int(m.group(2))
        end = int(m.group(3)) * 60 + int(m.group(4))
        spoken = " ".join(m.group(5).split())
        segments.append((start, end, spoken))
    return segments


def _ts(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def mp4_seconds(path: Path = HERE / "demo.mp4") -> float:
    data = path.read_bytes()
    i = data.find(b"mvhd")
    if i < 0:
        raise ValueError(f"{path} has no mvhd box")
    if data[i + 4] == 1:  # version 1: 64-bit times
        timescale, duration = struct.unpack(">IQ", data[i + 24:i + 36])
    else:
        timescale, duration = struct.unpack(">II", data[i + 16:i + 24])
    return duration / timescale


def build_srt(video_seconds: float | None = None) -> str:
    if video_seconds is None:
        video_seconds = mp4_seconds()
    segments = parse_segments()
    budget = segments[-1][1]
    scale = video_seconds / budget
    cues, idx = [], 1
    for start, end, spoken in segments:
        sentences = [s.strip() for s in
                     re.split(r"(?<=[.!?])\s+", spoken) if s.strip()]
        span = (end - start) * scale
        per = span / max(len(sentences), 1)
        for i, sentence in enumerate(sentences):
            cues.append(
                f"{idx}\n{_ts(start * scale + i * per)} --> "
                f"{_ts(start * scale + (i + 1) * per)}\n{sentence}\n")
            idx += 1
    return "\n".join(cues)


if __name__ == "__main__":
    secs = float(sys.argv[1]) if len(sys.argv) > 1 else None
    print(build_srt(secs))
