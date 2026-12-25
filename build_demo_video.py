#!/usr/bin/env python3
"""Animated demo video v2: PIL frame renderer -> ffmpeg pipe.

Reuses the narration audio extracted from the v1 draft (423 words,
2:48). Scene boundaries follow the narration segments, aligned by
silence detection on the audio track. 1920x1080 @ 24fps.
Numbers: 20 families, transfer 0/20 -> 20/20, recall 100%,
slice ~145 vs full ~1,718 tokens (91.6% saved), self-learning 20/20.
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 24
DUR = 192.3
BG = (13, 18, 32)
PANEL = (24, 32, 52)
PANEL2 = (31, 42, 68)
INK = (235, 240, 250)
MUT = (150, 163, 190)
CYAN = (56, 225, 198)
BLUE = (96, 165, 250)
AMBER = (251, 191, 36)
RED = (248, 90, 90)
GREEN = (74, 222, 128)
PURPLE = (192, 132, 252)

FD = "/usr/share/fonts/truetype/dejavu/"
FONTS = {}
def font(size, bold=False, mono=False):
    key = (size, bold, mono)
    if key not in FONTS:
        name = ("DejaVuSansMono-Bold.ttf" if mono and bold else
                "DejaVuSansMono.ttf" if mono else
                "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
        FONTS[key] = ImageFont.truetype(FD + name, size)
    return FONTS[key]

def clamp(x): return max(0.0, min(1.0, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def ease(x): return 1 - (1 - clamp(x)) ** 3
def lerp(a, b, x): return a + (b - a) * x
def blend(c, a, base=BG):
    return tuple(int(lerp(base[i], c[i], clamp(a))) for i in range(3))

def text(d, xy, s, size=36, color=INK, bold=False, mono=False,
         anchor="la", alpha=1.0):
    d.text(xy, s, font=font(size, bold, mono), fill=blend(color, alpha),
           anchor=anchor)

def rrect(d, box, r=18, fill=PANEL, outline=None, width=2, alpha=1.0):
    if box[2]-box[0] < 3 or box[3]-box[1] < 3: return
    r = max(0, min(r, int((box[2]-box[0]-2)//2), int((box[3]-box[1]-2)//2)))
    d.rounded_rectangle(box, r, fill=blend(fill, alpha) if fill else None,
                        outline=blend(outline, alpha) if outline else None,
                        width=width)

def chip(d, cx, cy, s, color, alpha=1.0, size=34):
    f = font(size, True)
    w = d.textlength(s, font=f) + 56
    rrect(d, [cx - w / 2, cy - 36, cx + w / 2, cy + 36], 36,
          fill=PANEL2, outline=color, width=3, alpha=alpha)
    text(d, (cx, cy), s, size, color, True, anchor="mm", alpha=alpha)
    return w

def header(d, s, t):
    text(d, (90, 64), "UPSOLVE MEMORY", 30, CYAN, True)
    text(d, (1830, 64), s, 30, MUT, anchor="ra")

def datapack(d, cx, cy, scale=1.0, glow=0.0, cards=0):
    w, h = 400 * scale, 250 * scale
    if glow > 0:
        for i in range(3, 0, -1):
            rrect(d, [cx - w/2 - i*14, cy - h/2 - i*14,
                      cx + w/2 + i*14, cy + h/2 + i*14], 30,
                  fill=None, outline=blend(CYAN, glow * 0.18), width=3)
    rrect(d, [cx - w/2, cy - h/2, cx + w/2, cy + h/2], 26,
          fill=(18, 44, 52), outline=CYAN, width=4)
    text(d, (cx, cy - h/2 + 44 * scale), "MEKO DATAPACK", int(34*scale),
         CYAN, True, anchor="mm")
    for i in range(cards):
        yy = cy - 30 * scale + i * 52 * scale
        rrect(d, [cx - w/2 + 34*scale, yy, cx + w/2 - 34*scale,
                  yy + 40 * scale], 10, fill=PANEL2, outline=PURPLE, width=2)
        text(d, (cx, yy + 20 * scale), "lesson", int(26*scale), PURPLE,
             anchor="mm")

def lesson_card(d, cx, cy, alpha=1.0, scale=1.0, title="LESSON",
                lines=("inclusive endpoints:", "merge when next.start <= cur.end")):
    w, h = 680 * scale, 190 * scale
    rrect(d, [cx - w/2, cy - h/2, cx + w/2, cy + h/2], 20,
          fill=(44, 34, 66), outline=PURPLE, width=3, alpha=alpha)
    text(d, (cx - w/2 + 34*scale, cy - h/2 + 22*scale), title,
         int(30*scale), PURPLE, True, alpha=alpha)
    for i, ln in enumerate(lines):
        text(d, (cx - w/2 + 34*scale, cy - h/2 + (74 + i*48)*scale), ln,
             int(32*scale), INK, mono=True, alpha=alpha)

def stamp(d, cx, cy, s, color, p):
    if p <= 0: return
    sc = lerp(2.2, 1.0, ease(p))
    size = int(92 * sc)
    f = font(size, True)
    w = d.textlength(s, font=f)
    a = clamp(p * 2)
    rrect(d, [cx - w/2 - 40, cy - size*0.72, cx + w/2 + 40, cy + size*0.72],
          18, fill=None, outline=blend(color, a), width=7)
    text(d, (cx, cy), s, size, color, True, anchor="mm", alpha=a)

def interval_bar(d, x, y, x1, x2, unit, color, label, alpha=1.0):
    rrect(d, [x + x1*unit, y, x + x2*unit, y + 54], 12, fill=color,
          alpha=alpha)
    text(d, (x + (x1+x2)/2*unit, y + 27), label, 32, (10, 14, 24), True,
         mono=True, anchor="mm", alpha=alpha)

def fly(p, p0, p1, lift=260):
    x = lerp(p0[0], p1[0], ease(p))
    y = lerp(p0[1], p1[1], ease(p)) - math.sin(clamp(p) * math.pi) * lift
    return x, y

# ---------------------------------------------------------------- scenes
def scene_hook(d, t):  # 0 - 19.6
    a = ease(seg(t, 0.2, 1.6))
    text(d, (960, 250), "Upsolve Memory", 130, INK, True, anchor="mm", alpha=a)
    text(d, (960, 360), "a multi-agent review coach that never repeats a mistake",
         42, MUT, anchor="mm", alpha=ease(seg(t, 1.2, 2.6)))
    agents = [("Solver", BLUE, 480), ("Reviewer", PURPLE, 960), ("Coach", AMBER, 1440)]
    for i, (name, c, x) in enumerate(agents):
        p = ease(seg(t, 3 + i * 1.1, 4 + i * 1.1))
        if p > 0:
            cy = lerp(760, 560, p)
            chip(d, x, cy, name, c, alpha=p, size=44)
            # line to datapack
            q = seg(t, 7 + i * 0.8, 8.4 + i * 0.8)
            if q > 0:
                d.line([x, 620, lerp(x, 960, ease(q)), lerp(620, 800, ease(q))],
                       fill=blend(c, 0.8), width=4)
    dp = ease(seg(t, 6.4, 7.6))
    if dp > 0:
        datapack(d, 960, 880, scale=lerp(0.6, 1.0, dp),
                 glow=0.5 + 0.5 * math.sin(t * 2.4), cards=1)
    text(d, (960, 1020), "One agent's failure becomes every agent's advantage.",
         40, CYAN, True, anchor="mm", alpha=ease(seg(t, 12, 13.6)))

def scene_failure(d, t):  # 19.6 - 45.9
    header(d, "1 · THE FAILURE", t)
    text(d, (90, 140), "Merge Intervals", 58, INK, True)
    chip(d, 1560, 168, "Solver", BLUE, size=38)
    # code card, typewriter
    rrect(d, [90, 240, 1010, 560], 20, fill=(16, 22, 38), outline=PANEL2, width=2)
    lines = [("def merge(intervals):", INK),
             ("    intervals.sort()", INK),
             ("    for s, e in intervals:", INK),
             ("        if s < cur_end:   # strict!", RED),
             ("            cur_end = max(cur_end, e)", INK),
             ("        else: out.append([s, e])", INK)]
    for i, (ln, c) in enumerate(lines):
        p = seg(t, 21.5 + i * 1.5, 22.8 + i * 1.5)
        n = int(len(ln) * p)
        if n:
            text(d, (130, 285 + i * 46), ln[:n], 34, c, mono=True)
    if t > 30:
        # blinking caret on the buggy line
        if int(t * 2) % 2 == 0:
            d.rectangle([130, 285 + 3 * 46 + 40, 880, 285 + 3 * 46 + 44],
                        fill=RED)
    # interval bars: [1,2] [2,3] touch at endpoint
    bx, unit = 240, 210
    p = ease(seg(t, 31, 32.4))
    if p > 0:
        interval_bar(d, bx, 640, 1, 2, unit, BLUE, "[1, 2]", alpha=p)
        interval_bar(d, bx, 640, 2, 3, unit, AMBER, "[2, 3]", alpha=p)
        # touching endpoint marker
        ex = bx + 2 * unit
        pulse = 12 + 6 * math.sin(t * 6)
        d.ellipse([ex - pulse, 667 - pulse, ex + pulse, 667 + pulse],
                  outline=RED, width=5)
        text(d, (ex, 740), "touch at endpoint 2 — inclusive!", 34, RED,
             anchor="mm")
    p = ease(seg(t, 34, 35.2))
    if p > 0:
        text(d, (90, 810), "expected", 34, MUT, alpha=p)
        interval_bar(d, bx, 790, 1, 3, unit, GREEN, "[1, 3]", alpha=p)
        text(d, (90, 895), "got", 34, MUT, alpha=p)
        interval_bar(d, bx, 875, 1, 2, unit, RED, "[1, 2]", alpha=p)
        interval_bar(d, bx, 875, 2, 3, unit, RED, "[2, 3]", alpha=p)
    stamp(d, 1500, 420, "FAIL", RED, seg(t, 36, 36.7))
    # reviewer writes lesson, card flies to datapack
    rp = ease(seg(t, 37.5, 38.6))
    if rp > 0:
        chip(d, 1500, 600, "Reviewer", PURPLE, alpha=rp, size=38)
    datapack(d, 1580, 880, scale=0.85,
             glow=ease(seg(t, 43.5, 44.5)), cards=1 if t > 44 else 0)
    fp = seg(t, 40.5, 44)
    if 0 < fp < 1:
        x, y = fly(fp, (760, 800), (1580, 880), lift=300)
        lesson_card(d, x, y, scale=lerp(1.0, 0.45, ease(fp)))
        text(d, (1160, 520), "memory_promote", 36, PURPLE, True, mono=True,
             anchor="mm", alpha=clamp(math.sin(fp * math.pi) * 1.6))
    elif t >= 44:
        text(d, (1580, 700), "promoted to shared memory", 32, CYAN,
             anchor="mm", alpha=ease(seg(t, 44, 44.8)))

def scene_transfer(d, t):  # 45.9 - 76.7
    header(d, "2 · THE TRANSFER", t)
    text(d, (90, 140), "Insert Interval — a different problem", 54, INK, True)
    chip(d, 1620, 168, "new Solver", BLUE, size=38)
    datapack(d, 330, 830, scale=0.9, glow=0.4, cards=1)
    bx, unit = 700, 190
    p = ease(seg(t, 48, 49.4))
    if p > 0:
        interval_bar(d, bx, 330, 1, 2, unit, BLUE, "[1, 2]", alpha=p)
        interval_bar(d, bx, 330, 2, 3, unit, AMBER, "[2, 3]", alpha=p)
        text(d, (bx + 2.5*unit, 300), "new", 30, AMBER, True, anchor="mm", alpha=p)
    # memory OFF -> repeat mistake
    off = seg(t, 52, 58)
    if t < 63:
        chip(d, 960, 500, "memory OFF", RED, alpha=ease(seg(t, 51, 52)), size=42)
        if off > 0:
            text(d, (960, 610), "if s < cur_end:  # same bug again", 38, RED,
                 mono=True, anchor="mm", alpha=ease(off))
        stamp(d, 960, 760, "FAIL", RED, seg(t, 57, 57.7))
    # memory ON: lesson slice flies back
    on = seg(t, 63, 76.7)
    if on > 0:
        chip(d, 960, 500, "memory ON", GREEN, alpha=ease(seg(t, 63, 64)), size=42)
        fp = seg(t, 64.5, 68)
        if 0 < fp < 1:
            x, y = fly(fp, (330, 830), (1150, 640), lift=240)
            lesson_card(d, x, y, scale=lerp(0.45, 0.95, ease(fp)),
                        title="RECALLED SLICE · ~145 tokens")
        if t >= 68:
            lesson_card(d, 1150, 640, scale=0.95,
                        title="RECALLED SLICE · ~145 tokens")
            text(d, (960, 800), "if s <= cur_end:  # lesson applied", 38,
                 GREEN, mono=True, anchor="mm", alpha=ease(seg(t, 68.4, 69.4)))
        stamp(d, 1620, 830, "PASS", GREEN, seg(t, 70, 70.7))
        text(d, (960, 1010),
             "recall via knowledgebase_search(datapack_id) — promote moves lessons into the KB",
             32, MUT, anchor="mm", alpha=ease(seg(t, 72, 73.4)))

FAMILIES = ["endpoints", "boundaries", "prefix sums", "DP base", "knapsack",
            "greedy order", "BFS timing", "two-sum", "sliding window",
            "Dijkstra", "neg. modulo", "float eps", "mono. stack", "k-th index",
            "anagram", "grid edges", "DSU root", "xor prefix", "sort ties",
            "floor div"]

def scene_metrics(d, t):  # 76.7 - 117.4
    header(d, "3 · IT GENERALIZES", t)
    # family chips pop in
    if t < 96:
        text(d, (90, 140), "20 mistake families · 40 seed problems", 54, INK, True)
        for i, name in enumerate(FAMILIES):
            p = ease(seg(t, 78 + i * 0.55, 78.7 + i * 0.55))
            if p <= 0: continue
            cx = 300 + (i % 5) * 340
            cy = 330 + (i // 5) * 150
            chip(d, cx, cy, name, [BLUE, CYAN, PURPLE, AMBER][i % 4],
                 alpha=p, size=32)
        text(d, (960, 1010), "fresh datapack per family — controlled experiment",
             36, MUT, anchor="mm", alpha=ease(seg(t, 90, 91.4)))
        return
    # bars 0/20 vs 20/20
    text(d, (90, 140), "Transfer problems passed", 54, INK, True)
    for row, (label, val, color, t0) in enumerate([
            ("memory OFF", 0, RED, 97), ("memory ON", 20, GREEN, 99.5)]):
        y = 300 + row * 170
        text(d, (90, y + 30), label, 42, color, True)
        rrect(d, [470, y, 1470, y + 84], 16, fill=PANEL, outline=PANEL2)
        p = ease(seg(t, t0, t0 + 3.2))
        if val and p > 0:
            rrect(d, [470, y, 470 + 1000 * p, y + 84], 16, fill=color)
        n = int(round(val * p))
        text(d, (1540, y + 42), f"{n}/20", 64, color, True, anchor="lm")
    text(d, (960, 700), "recall precision 100%", 48, CYAN, True, anchor="mm",
         alpha=ease(seg(t, 104, 105.2)))
    # token bars
    tp = ease(seg(t, 106.5, 110))
    if tp > 0:
        text(d, (90, 790), "full datapack", 36, MUT, alpha=tp)
        rrect(d, [470, 762, 470 + 1000 * tp, 822], 12, fill=AMBER, alpha=tp)
        text(d, (1540, 792), "~1,718 tok", 40, AMBER, True, anchor="lm", alpha=tp)
        sp = ease(seg(t, 108.5, 111.5))
        text(d, (90, 890), "recalled slice", 36, MUT, alpha=sp)
        rrect(d, [470, 862, 470 + 84 * sp, 922], 12, fill=CYAN, alpha=sp)
        text(d, (600, 892), "~145 tok", 40, CYAN, True, anchor="lm", alpha=sp)
        text(d, (1250, 892), "91.6% saved", 48, GREEN, True, anchor="lm",
             alpha=ease(seg(t, 111, 112.2)))
    # pipeline counters
    cp = seg(t, 113, 116)
    if cp > 0:
        stats = [("lessons", 20), ("traces", 80), ("artifacts", 60),
                 ("Coach queue", 21)]
        for i, (label, val) in enumerate(stats):
            cx = 330 + i * 420
            n = int(round(val * ease(seg(t, 113 + i * 0.5, 115 + i * 0.5))))
            text(d, (cx, 990), str(n), 56, INK, True, anchor="mm")
            text(d, (cx, 1040), label, 30, MUT, anchor="mm")

def scene_arch(d, t):  # 117.4 - 149.4
    header(d, "4 · ARCHITECTURE + SELF-LEARNING", t)
    if t < 133:
        datapack(d, 960, 560, scale=1.05, glow=0.6, cards=2)
        nodes = ["conversations\n+ traces", "private → shared\nmemory",
                 "knowledgebase\nchecklists", "versioned\nartifacts",
                 "attempt\nstatistics", "token\ntracking"]
        for i, name in enumerate(nodes):
            ang = math.radians(-90 + i * 60)
            x, y = 960 + 640 * math.cos(ang), 560 + 360 * math.sin(ang)
            p = ease(seg(t, 118.5 + i * 1.6, 119.5 + i * 1.6))
            if p <= 0: continue
            pulse = 0.75 + 0.25 * math.sin(t * 3 + i)
            d.line([960, 560, x, y], fill=blend(CYAN, 0.45 * p), width=3)
            rrect(d, [x - 190, y - 72, x + 190, y + 72], 18, fill=PANEL,
                  outline=blend(CYAN, pulse), width=3, alpha=p)
            for j, ln in enumerate(name.split("\n")):
                text(d, (x, y - 28 + j * 52), ln, 36, INK, True,
                     anchor="mm", alpha=p)
        # precise claim, re-cut into demo.mp4 2026-12-25
        text(d, (960, 1020), "20 lessons promoted on Meko Cloud free tier (15 recall-verified, rounds 3+4+8)",
             36, MUT, anchor="mm", alpha=ease(seg(t, 129, 130.4)))
        return
    # self-learning replay
    text(d, (90, 140), "Self-learning replay", 54, INK, True)
    # search bar
    rrect(d, [360, 280, 1560, 380], 50, fill=PANEL, outline=BLUE, width=3)
    q = "search: inclusive endpoint merge lesson"
    n = int(len(q) * seg(t, 134, 136.4))
    text(d, (430, 330), q[:n], 38, INK, mono=True, anchor="lm")
    if 137 < t < 142:
        text(d, (960, 500), "0 hits — weak search logged as shortfall", 44,
             RED, True, anchor="mm", alpha=ease(seg(t, 137, 138)))
        text(d, (960, 580), "20/20 weak searches before the lesson", 38, MUT,
             anchor="mm", alpha=ease(seg(t, 138.4, 139.4)))
    fp = seg(t, 140.5, 143.5)
    if 0 < fp < 1:
        x, y = fly(fp, (960, 880), (960, 560), lift=60)
        lesson_card(d, x, y, scale=0.8)
        text(d, (1330, 720), "promote", 38, PURPLE, True, mono=True,
             anchor="mm", alpha=clamp(math.sin(fp * math.pi) * 1.6))
    if t >= 143.5:
        text(d, (960, 500), "same query → HIT", 56, GREEN, True,
             anchor="mm", alpha=ease(seg(t, 143.5, 144.4)))
        # check circle
        p = ease(seg(t, 144, 145))
        cx, cy, r = 960, 660, 70
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GREEN, width=8)
        pts = [(cx - 38, cy), (cx - 10, cy + 30), (cx + 42, cy - 34)]
        if p > 0.5:
            d.line(pts[:2], fill=GREEN, width=10)
        if p > 0.8:
            d.line(pts[1:], fill=GREEN, width=10)
        cnt = int(round(20 * ease(seg(t, 144.6, 147))))
        text(d, (960, 850), f"{cnt}/20 shortfalls closed after promote",
             46, CYAN, True, anchor="mm")
        text(d, (960, 950), "any model / MCP client on top · deterministic core, no paid model",
             34, MUT, anchor="mm", alpha=ease(seg(t, 147, 148.2)))

def scene_close(d, t):  # 149.4 - 168.4
    a = ease(seg(t, 149.8, 151.4))
    datapack(d, 960, 330, scale=0.95, glow=0.5 + 0.5 * math.sin(t * 2.4),
             cards=2)
    for i, (name, c, x) in enumerate([("Solver", BLUE, 480),
                                      ("Reviewer", PURPLE, 960),
                                      ("Coach", AMBER, 1440)]):
        chip(d, x, 620, name, c, alpha=ease(seg(t, 151 + i * 0.8, 152 + i * 0.8)),
             size=40)
    text(d, (960, 790), "Remember everything. Repeat nothing.", 76, INK, True,
         anchor="mm", alpha=ease(seg(t, 154, 155.6)))
    text(d, (960, 900), "setup is one command in the repo", 38, MUT,
         anchor="mm", alpha=ease(seg(t, 158, 159.4)))
    text(d, (960, 1010),
         "Built with AI assistance — the rules explicitly allow any model and MCP client.",
         32, MUT, anchor="mm", alpha=ease(seg(t, 162, 163.4)))

CONVENTIONS = ["end-exclusive", "tiebreak name desc", "1-based wrap",
               "ordered pairs", "diagonal adjacency", "round half down",
               "upper median", "+5 more club rules"]

def scene_private(d, t):  # 149.4 - 173.4
    t0 = 149.4
    header(d, "5 · PRIVATE KNOWLEDGE", t)
    text(d, (90, 140), "What no model weight contains", 54, INK, True)
    text(d, (90, 220), "12 arbitrary club conventions — unguessable by design",
         38, MUT, alpha=ease(seg(t, t0 + 1, t0 + 2.2)))
    if t < t0 + 9:
        for i, name in enumerate(CONVENTIONS):
            p = ease(seg(t, t0 + 2.5 + i * 0.6, t0 + 3.2 + i * 0.6))
            if p <= 0: continue
            cx = 480 + (i % 2) * 960
            cy = 400 + (i // 2) * 140
            chip(d, cx, cy, name, [PURPLE, CYAN, AMBER, BLUE][i % 4],
                 alpha=p, size=36)
        text(d, (960, 1010),
             "textbook pitfalls live in weights — private conventions do not",
             36, MUT, anchor="mm", alpha=ease(seg(t, t0 + 7, t0 + 8.2)))
        return
    text(d, (90, 300), "Qwen3-30B · transfer problems passed", 44, INK, True)
    for row, (label, val, color, ts) in enumerate([
            ("memory OFF", 2, RED, t0 + 9.5),
            ("memory ON + gate", 9, GREEN, t0 + 13)]):
        y = 420 + row * 180
        text(d, (90, y + 30), label, 42, color, True)
        rrect(d, [560, y, 1460, y + 84], 16, fill=PANEL, outline=PANEL2)
        p = ease(seg(t, ts, ts + 3))
        if p > 0:
            rrect(d, [560, y, 560 + 900 * val / 12 * p, y + 84], 16,
                  fill=color)
        n = int(round(val * p))
        text(d, (1530, y + 42), f"{n}/12", 64, color, True, anchor="lm")
    text(d, (960, 820), "right lesson recalled 12/12 amid 20 distractor lessons",
         44, CYAN, True, anchor="mm", alpha=ease(seg(t, t0 + 18, t0 + 19.2)))
    text(d, (960, 888),
         "expanded to 24 conventions: 3/24 off -> 19/24 on+gate (repo)",
         38, CYAN, True, anchor="mm", alpha=ease(seg(t, t0 + 20, t0 + 21.2)))
    text(d, (960, 948),
         "model-extracted lessons only 3/12 (fix attempt 1/12) — extraction is the bottleneck",
         34, AMBER, anchor="mm", alpha=ease(seg(t, t0 + 20.6, t0 + 21.8)))
    text(d, (960, 1008),
         "pre-registered protocol · single run · caveats in README",
         30, MUT, anchor="mm", alpha=ease(seg(t, t0 + 21.2, t0 + 22.4)))

SCENES = [(19.6, scene_hook), (45.9, scene_failure), (76.7, scene_transfer),
          (117.4, scene_metrics), (149.4, scene_arch),
          (173.4, scene_private), (1e9, lambda d, t: scene_close(d, t - 24))]

def frame(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for end, fn in SCENES:
        if t < end:
            fn(d, t)
            break
    # progress bar
    d.rectangle([0, H - 8, W * t / DUR, H], fill=CYAN)
    return img

def main():
    here = Path(__file__).resolve().parent
    audio = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/narr.wav")
    out = here.parent / "files" / "upsolve-memory-demo-v2.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-",
           "-i", str(audio),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
           "-preset", "veryfast",
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
           "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(DUR * FPS)
    for i in range(total):
        proc.stdin.write(frame(i / FPS).tobytes())
        if i % 480 == 0:
            print(f"{i}/{total}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("wrote", out, "rc", proc.returncode)

if __name__ == "__main__":
    main()
