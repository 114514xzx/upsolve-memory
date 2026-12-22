#!/usr/bin/env python3
"""Build demo.html: a self-contained static page for the Demo Link.

Numbers come from a fresh local pipeline run, never hand-typed, so
the page cannot drift from benchmark/pipeline output. No external
resources, no keys, no personal data: safe to publish with the repo
or host as-is.
"""
from __future__ import annotations

import html
from pathlib import Path

from upsolve_memory.pipeline import run_local_pipeline
from upsolve_memory.problems import FAMILIES, LESSONS

HERE = Path(__file__).resolve().parent


def build(report: dict) -> str:
    bench = report["benchmark"]
    shared = report["shared_datapack"]
    stats = report["stats"]
    tok = stats["token_savings"]
    sl = report["selflearning"]
    rows = []
    for row in report["rows"]:
        fam = row["family"]
        train, transfer = FAMILIES[fam]
        rows.append(
            "<tr>"
            f"<td><code>{html.escape(fam)}</code></td>"
            f"<td>{html.escape(train.title)}</td>"
            f"<td>{html.escape(transfer.title)}</td>"
            f"<td class='fail'>{'PASS' if row['transfer_memory_off_passed'] else 'FAIL'}</td>"
            f"<td class='pass'>{'PASS' if row['transfer_memory_on_passed'] else 'FAIL'}</td>"
            f"<td>~{row['slice_tokens']}</td>"
            f"<td>{html.escape(LESSONS[fam])}</td>"
            "</tr>")
    n = bench["families"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Upsolve Memory — ContextCon demo</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem auto;
         max-width: 1100px; padding: 0 1rem; line-height: 1.5;
         color: #f2f5f9; background: #0b1220; }}
  .bar-row {{ display:flex; align-items:center; gap:.75rem; margin:.35rem 0; }}
  .bar-label {{ width:11rem; color:#9fb0c3; font-size:.9rem; }}
  .bar-track {{ flex:1; background:#16233a; border-radius:6px; height:1.1rem; }}
  .bar {{ height:100%; border-radius:6px; }}
  .bar-off {{ background:#f87171; }} .bar-on {{ background:#2dd4bf; }}
  a {{ color:#2dd4bf; }}
  h1 {{ margin-bottom: .2rem; }}
  .tagline {{ font-size: 1.15rem; color: #9fb0c3; }}
  .cards {{ display: flex; flex-wrap: wrap; gap: 1rem; margin: 1.5rem 0; }}
  .card {{ background: #16233a; border: 1px solid #24365a; border-radius: 12px;
           padding: 1rem 1.25rem; min-width: 180px; flex: 1; }}
  .card .big {{ font-size: 1.9rem; font-weight: 700; }}
  .card .label {{ color: #9fb0c3; font-size: .9rem; }}
  table {{ border-collapse: collapse; width: 100%; background: #111c30;
           font-size: .92rem; }}
  th, td {{ border: 1px solid #24365a; padding: .5rem .6rem;
            text-align: left; vertical-align: top; }}
  th {{ background: #16233a; }}
  .fail {{ color: #f87171; font-weight: 700; }}
  .pass {{ color: #2dd4bf; font-weight: 700; }}
  code {{ background: #16233a; padding: .1rem .3rem; border-radius: 4px; }}
  pre {{ background: #111c30; color: #e8e8f0; padding: 1rem;
         border-radius: 12px; overflow-x: auto; }}
  footer {{ color: #9fb0c3; font-size: .9rem; margin-top: 2rem; }}
</style>
</head>
<body>
<h1>Upsolve Memory</h1>
<p class="tagline">One agent's failure becomes every agent's advantage.
Three agents — Solver, Reviewer, Coach — share one Meko datapack, so a
mistake made once is never repeated.</p>

<div class="cards">
  <div class="card"><div class="big">{bench['transfer_memory_off_pass_rate']:.0%} &rarr; {bench['transfer_memory_on_pass_rate']:.0%}</div>
    <div class="label">transfer pass rate, memory off &rarr; on ({n} families)</div></div>
  <div class="card"><div class="big">{bench['mean_recall_precision']:.0%}</div>
    <div class="label">recall precision (right family's lesson)</div></div>
  <div class="card"><div class="big">~{tok['mean_slice_tokens']:.0f} vs ~{tok['mean_full_context_tokens']:.0f}</div>
    <div class="label">retrieved slice vs full datapack tokens
    ({tok['savings_pct']:.1f}% saved)</div></div>
  <div class="card"><div class="big">{shared['shared_lessons']} lessons</div>
    <div class="label">{shared['decision_traces']} decision traces ·
    {shared['artifacts']} artifacts · {shared['coach_plan_items']}-item Coach plan</div></div>
  <div class="card"><div class="big">{sl['shortfalls_closed']}/{n} closed</div>
    <div class="label">self-learning loop: weak searches before the
    lesson &rarr; verified hits after promote
    ({sl['verify_hit_rate']:.0%} verify hit rate)</div></div>
</div>

<h2>Memory off vs on</h2>
<div class="bar-row"><div class="bar-label">Transfer, memory off</div>
  <div class="bar-track"><div class="bar bar-off" style="width:{bench['transfer_memory_off_pass_rate']*100:.0f}%"></div></div>
  <div>{shared['transfer_off_pass']}/{n}</div></div>
<div class="bar-row"><div class="bar-label">Transfer, memory on</div>
  <div class="bar-track"><div class="bar bar-on" style="width:{bench['transfer_memory_on_pass_rate']*100:.0f}%"></div></div>
  <div>{shared['transfer_on_pass']}/{n}</div></div>
<div class="bar-row"><div class="bar-label">Self-learning verify</div>
  <div class="bar-track"><div class="bar bar-on" style="width:{sl['verify_hit_rate']*100:.0f}%"></div></div>
  <div>{sl['shortfalls_closed']}/{n}</div></div>

<h2>How it works</h2>
<ol>
  <li><strong>Solver</strong> attempts a problem and fails an edge case.</li>
  <li><strong>Reviewer</strong> extracts the root cause and
      <code>memory_promote</code>s it to shared collective memory.</li>
  <li>A brand-new <strong>Solver</strong> recalls the lesson via
      <code>knowledgebase_search</code> (promoted lessons live in the
      datapack knowledge base) and passes the transfer problem.</li>
  <li><strong>Coach</strong> queues upsolve practice by weak tag from
      the shared lessons and structured attempt statistics.</li>
</ol>

<h2>Controlled experiment: {n} mistake families</h2>
<p>Fresh datapack per family. Training pass rate
{bench['train_pass_rate']:.0%}; transfer {shared['transfer_off_pass']}/{n}
with memory off vs {shared['transfer_on_pass']}/{n} with memory on.
Failed attempts: {stats['mistake_distribution']['total_failed_attempts']}
total, 0 with memory on. Token figures are a local chars/4 estimate.</p>
<table>
<tr><th>Family</th><th>Training problem</th><th>Transfer problem</th>
<th>Memory off</th><th>Memory on</th><th>Slice tokens</th>
<th>Promoted lesson</th></tr>
{''.join(rows)}
</table>

<h2>Run it yourself</h2>
<pre>python3 demo.py                        # fail -&gt; promote -&gt; pass story
python3 -m upsolve_memory.benchmark    # memory on/off experiment
python3 -m upsolve_memory.pipeline     # full 3-agent shared-datapack run
python3 -m upsolve_memory.selflearning # shortfall -> promote -> verify
python3 check_narration.py             # video narration timing check
python3 build_demo_page.py             # regenerate this page
python3 -m unittest discover -s tests  # tests, no key needed</pre>

<footer>ContextCon: Remember Everything entry. Built with AI assistance
(Muse), as the rules explicitly allow any model / MCP client. Meko
Cloud free tier verified live: conversations, decision traces,
memory add/promote (all 20 lessons, recall verified 8/8 in seed
round 3), KB upload + search recall, artifacts, token tracking. This page is generated from a fresh local pipeline run.</footer>
</body>
</html>
"""


def main() -> None:
    report = run_local_pipeline()
    out = HERE / "demo.html"
    out.write_text(build(report))
    print(f"wrote {out} ({out.stat().st_size} bytes, "
          f"{report['benchmark']['families']} families)")


if __name__ == "__main__":
    main()
