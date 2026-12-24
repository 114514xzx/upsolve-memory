#!/usr/bin/env python3
"""Render PRESENTATION.pdf (11 slides, 16:9) from the verified numbers.
Numbers: 20-family benchmark/pipeline + recorded real-model results
through 2026-12-24 (incl. negative extraction v3). Re-run benchmark
before final export; if numbers move, update here + PRESENTATION.md."""
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

BG, INK, MUT, ACC, ACC2, CARD = "#0b1220", "#f2f5f9", "#9fb0c3", "#2dd4bf", "#fbbf24", "#16233a"
W, H = 13.33, 7.5

def slide(pdf, title, bullets, n, kicker="UPSOLVE MEMORY · CONTEXTCON"):
    fig = plt.figure(figsize=(W, H)); fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, H-0.14), W, 0.14, boxstyle="square,pad=0", fc=ACC, ec="none"))
    ax.text(0.7, H-0.75, kicker, color=ACC, fontsize=11, weight="bold")
    ax.text(0.7, H-1.45, title, color=INK, fontsize=34, weight="bold", va="top")
    y = H - 2.55
    for b in bullets:
        if b == "@@BARS":
            # transfer pass-rate bars: memory off 0/20 vs on 20/20
            for label, frac, val in [("memory off", 0.0, "0/20"),
                                     ("memory on", 1.0, "20/20")]:
                ax.text(0.7, y, label, color=MUT, fontsize=15, va="center")
                ax.add_patch(FancyBboxPatch((3.1, y-0.17), 7.6, 0.34,
                             boxstyle="round,pad=0.02,rounding_size=0.08",
                             fc=CARD, ec=ACC, lw=1.0))
                if frac > 0:
                    ax.add_patch(FancyBboxPatch((3.1, y-0.17), 7.6*frac, 0.34,
                                 boxstyle="round,pad=0.02,rounding_size=0.08",
                                 fc=ACC, ec="none"))
                ax.text(11.0, y, val, color=ACC2, fontsize=16,
                        weight="bold", va="center")
                y -= 0.62
            y -= 0.15; continue
        if b.startswith("##"):
            lines = textwrap.wrap(b[2:].strip(), 78)
            ax.text(0.7, y, "\n".join(lines), color=ACC2, fontsize=19, weight="bold", va="top", linespacing=1.3)
            y -= 0.44 * len(lines) + 0.18; continue
        if b.startswith("`"):
            for line in b.strip("`").split("\n"):
                ax.text(1.0, y, line, color=ACC, fontsize=15, family="monospace", va="top"); y -= 0.42
            y -= 0.25; continue
        lines = textwrap.wrap(b, 88)
        ax.text(0.7, y, "▸", color=ACC, fontsize=17, va="top")
        ax.text(1.1, y, "\n".join(lines), color=INK, fontsize=17, va="top", linespacing=1.45)
        y -= 0.42 * len(lines) + 0.30
    ax.text(W-0.7, 0.45, str(n), color=MUT, fontsize=12, ha="right")
    ax.text(0.7, 0.45, "Built with AI assistance (Muse) — rules allow any model / MCP client", color=MUT, fontsize=10)
    pdf.savefig(fig, facecolor=BG); plt.close(fig)

def title_slide(pdf):
    fig = plt.figure(figsize=(W, H)); fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, H-0.14), W, 0.14, boxstyle="square,pad=0", fc=ACC, ec="none"))
    ax.text(0.9, 5.9, "Upsolve Memory", color=INK, fontsize=58, weight="bold")
    ax.text(0.9, 5.15, "One agent's failure becomes every agent's advantage.", color=ACC, fontsize=26, weight="bold", va="top")
    ax.text(0.9, 4.35, "A competitive-programming review coach where three agents\nshare one Meko datapack: Solver attempts, Reviewer promotes\nlessons, Coach queues practice by weak tag.", color=MUT, fontsize=19, linespacing=1.6, va="top")
    for i, (big, small) in enumerate([("0% → 100%", "transfer pass, memory off → on"),
                                      ("20 / 20", "mistake families, recall precision 100%"),
                                      ("91.6%", "token saving, slice vs full datapack")]):
        x = 0.9 + i * 4.05
        ax.add_patch(FancyBboxPatch((x, 0.9), 3.7, 1.7, boxstyle="round,pad=0.08,rounding_size=0.18", fc=CARD, ec=ACC, lw=1.2))
        ax.text(x+0.3, 2.15, big, color=ACC2, fontsize=30, weight="bold")
        ax.text(x+0.3, 1.55, small, color=MUT, fontsize=12.5)
    ax.text(0.9, 0.45, "ContextCon: Remember Everything · Built with AI assistance (Muse), as the rules explicitly allow", color=MUT, fontsize=11)
    pdf.savefig(fig, facecolor=BG); plt.close(fig)

SLIDES = [
 ("The problem: agents have amnesia", [
   "Every fresh coding agent relearns the same edge cases the hard way.",
   "Competitive programmers already know the fix: upsolve — review every failure, tag the root cause, drill the same family.",
   "Upsolve Memory gives that routine to a team of agents, with Meko as the shared, persistent memory between them."]),
 ("Three agents, one datapack", [
   "##Solver — attempts, recalls before writing (context_search, artifacts)",
   "##Reviewer — failures → root-cause lessons (memory_add → memory_promote)",
   "##Coach — queues upsolve practice by weak tag (shared memory + KB)",
   "Plus conversations with reasoning (decision traces), KB checklists, versioned artifacts, track_token_usage."]),
 ("The failure (live)", [
   "Fresh Solver, Merge Intervals, inclusive endpoints:",
   "`[FAIL] Solver, first encounter: merge-intervals\n       expected [[1, 3]], got [[1, 2], [2, 3]]`",
   "[1,2] + [2,3] touch at an endpoint — inclusive intervals merge.",
   "Reviewer writes the root cause to private memory, then memory_promote lifts it to shared collective memory."]),
 ("The transfer (the money shot)", [
   "Brand-new Solver, different problem (Insert Interval):",
   "`[FAIL] New Solver, memory off (amnesia baseline)\n[PASS] New Solver, memory on (context_search)`",
   "Memory off: repeats the exact mistake. Memory on: recalls the promoted lesson, passes first try.",
   "No session state carried over — the datapack is the memory."]),
 ("It generalizes: 20 mistake families", [
   "Interval endpoints · binary-search boundary · prefix-sum off-by-one · DP base case",
   "Knapsack item reuse · greedy sort-by-end · BFS visited-on-enqueue · two-sum self-pairing",
   "Sliding-window shrink · Dijkstra stale entries · negative modulo wrap · float tolerance",
   "Monotonic stack · k-th index · anagram counts · grid boundary neighbours",
   "DSU root finding · prefix-xor range · sort tie-break · floor division",
   "Each family: training + transfer, lesson, KB checklist. All 20 mapped to real CF problems (CF_MAPPING.md)."]),
 ("Controlled experiment", [
   "Fresh datapack per family, so families cannot leak into each other:",
   "@@BARS",
   "##Training 0% (0/20) · Transfer off 0% · Transfer on 100%",
   "##Recall precision 100% · Slice ~145 vs full ~1,718 tokens (91.6% saved, 11.9x)",
   "Textbook 17/20 vs 17/20; hard 4/8→5/8; Qwen+gate 15/16 — no gain claimed.",
   "Private 3/24→19/24; extracted 3/12; v3 fix 1/12 (negative). CF cases 166A/279B/189A."]),
 ("Shared-datapack pipeline", [
   "One datapack, all 20 families, three agents:",
   "Transfer: 0/20 memory-off vs 20/20 memory-on",
   "20 shared lessons · 80 decision traces · 60 solution artifacts",
   "Coach plan: 21 items (20 weak tags + upsolve routine)",
   "Structured stats: per-family pass rates, mistake distribution (40 failed attempts, 0 with memory on), token savings."]),
 ("A real Meko semantics finding", [
   "memory_promote moves a lesson out of the private mem0 store into the datapack knowledge base — promoted lessons are recalled with knowledgebase_search (explicit datapack_id), not memory_search.",
   "Spot-checked live on Meko Cloud (free tier, no card): conversations, decision traces, memory_add/promote, KB upload + indexing, KB recall, artifact_put/get; track_token_usage called once recording a local estimate.",
   "All 20 lessons in Cloud (round 3, 2026-12-22); KB indexed; recall verified per round 15 lessons (3+4+8, latest 8/8). Self-learning: 20/20 weak -> 20/20 closed."]),
 ("Why it wins the rubric", [
   "##Meko use (30%) — every context part: conversations, private→shared memory, KB, artifacts, traces, token tracking",
   "##Impact (25%) — upsolving is a daily routine; shared memory means never solving it twice",
   "##Technical (20%) — controlled on/off experiment, deterministic core (no paid model), 44 tests",
   "##Innovation (15%) — failure-as-curriculum + promote→KB recall finding",
   "##Presentation (10%) — one story: fail → promote → pass"]),
 ("Try it", [
   "`python3 demo.py                        # fail -> promote -> pass\npython3 -m upsolve_memory.benchmark    # 20-family experiment\npython3 -m upsolve_memory.pipeline     # 3-agent shared datapack\npython3 build_demo_page.py             # static demo page\npython3 -m unittest discover -s tests  # 44 tests, no key needed`",
   "Any model / MCP client can sit on top; the memory contract stays.",
   "##Upsolve Memory — remember everything, repeat nothing."]),
]

if __name__ == "__main__":
    with PdfPages("PRESENTATION.pdf") as pdf:
        title_slide(pdf)
        for i, (t, b) in enumerate(SLIDES, 2):
            slide(pdf, t, b, i)
    print("PRESENTATION.pdf: 11 slides")
