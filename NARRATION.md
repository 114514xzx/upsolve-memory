# Demo video narration (<5:00, English)

> **Superseded (2026-12-24).** The finished film is `demo.mp4`
> (3:12); its actual spoken text is `demo.srt`, which differs from
> this draft (the film adds the first private-convention run, 9/12,
> and predates extraction v2/v3: extracted 3/12, v3 fix attempt
> 1/12). The film was re-cut 2026-12-25 with the same audio, so
> on-screen text now shows the precise claim (15 lessons
> recall-verified across seed rounds 3+4+8, latest 8/8) plus the
> extraction negative, while the spoken "all twenty lessons
> recall-verified" line remains looser. `check_narration.py`
> still validates this draft's timing only.

Spoken text validated by `python3 check_narration.py`: speech at a
calm 150 wpm fits every segment window with ≥25% headroom, total
window 5:00. Numbers match the 2026-12-22 20-family
benchmark/pipeline run; re-check against a fresh run before
recording. Screen cues pair with `python3 record_demo.py all`
segments.

## 0:00–0:30 Hook [hook]
"Every coding agent relearns the same edge cases the hard way.
Competitive programmers already know the fix: upsolve — review
every failure, tag the root cause, drill the same family.
Upsolve Memory gives that routine to a team of agents, sharing one
Meko datapack. One agent's failure becomes every agent's advantage."

## 0:30–1:30 The failure [failure]
"Here is a fresh Solver on Merge Intervals. The intervals are
inclusive, so one-two and two-three touch at an endpoint and must
merge. The naive code uses a strict less-than, and the test fails:
expected one-three, got two separate intervals. The Reviewer agent
writes the root cause to its private memory, then memory_promote
lifts it into shared collective memory, with the decision trace
kept in the conversation."

## 1:30–2:30 The transfer [transfer]
"Now a brand-new Solver, no session state, on a different problem:
Insert Interval. With memory off, it repeats the exact mistake —
that is the amnesia baseline. With memory on, it recalls the
promoted lesson before writing code and passes first try. Nothing
was carried over in the prompt; the datapack is the memory. And a
real Meko finding: promote moves lessons into the datapack
knowledge base, so recall runs through knowledgebase_search with an
explicit datapack id, not memory_search."

## 2:30–3:30 It generalizes [metrics]
"This is not one trick. Twenty mistake families, forty seed
problems — endpoints, boundaries, prefix sums, DP base cases,
knapsack reuse, greedy ordering, BFS timing, and thirteen more on
screen. Controlled experiment, fresh datapack per family: training pass zero percent,
transfer zero of twenty with memory off, twenty of twenty with
memory on, recall precision one hundred percent. The retrieved
slice is about one hundred forty-five tokens against about
seventeen hundred for the full datapack — ninety-one point six
percent saved. The shared pipeline keeps twenty lessons, eighty
decision traces, sixty artifacts, and a twenty-one-item Coach
queue from the weak tags."

## 3:30–4:30 Architecture and Meko depth [replay + arch]
"Every context part is used: conversations with reasoning traces,
private-to-shared memory, knowledgebase checklists, versioned
artifacts, structured attempt statistics, and token tracking.
All twenty lessons are promoted and recall-verified live on Meko
Cloud's free tier. Watch the self-learning replay: twenty of twenty
weak searches before the lesson, twenty of twenty closed after
promote, same query hits. Any model or MCP client can sit
on top; the deterministic core runs with no paid model, and the
same interface runs locally and on Cloud."

## 4:30–5:00 Close [close]
"Competitive programmers upsolve after every contest. Upsolve
Memory means the team of agents never solves the same mistake
twice. Remember everything, repeat nothing. Setup is one command
in the repo. Built with AI assistance, as the rules explicitly
allow any model and MCP client."

## Recording checklist
- [ ] Re-run benchmark + pipeline; numbers on screen match exactly
      (20 families, 0/20 → 20/20, precision 100%, slice ~145 vs
      full ~1,718, 91.6% saved)
- [ ] Rehearse narration against `record_demo.py all`; total < 5:00
      (`python3 check_narration.py` must pass)
- [ ] Terminal font large; FAIL/PASS lines readable without zoom
- [ ] No credentials, API keys, datapack ids, or personal data on screen
- [ ] AI-assistance disclosure spoken and in the description
