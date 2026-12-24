"""Recall robustness under noise — the anti-circularity check.

The headline benchmark uses a fresh datapack per family, so recall
precision there is close to trivial.  This experiment removes that
crutch:

- ONE shared datapack holds all 20 promoted lessons plus 60 distractor
  notes (generic near-miss advice sharing vocabulary with real lessons).
- Two query modes: (a) symptom query — the failure-symptom phrasing a
  Solver issues after seeing a failed test (``search_query``);
  (b) raw statement query — title + statement only, no family tag,
  what a Solver could ask before knowing anything.  Mode (b) is the
  honest weak spot of keyword ranking; Meko's server-side hybrid
  (semantic) search is the intended production path; Cloud recall was
spot-checked per seed round (15 lessons verified across rounds
3+4+8, latest 8/8), which is not a benchmark of hybrid ranking.
- We report top-1 / top-3 hit rate and precision@3, plus the token
  size of the top-3 slice an agent would really receive.

Local and deterministic; mirrors what knowledgebase_search ranking
must do on Meko Cloud (spot-checked live for 15 of the 20 lessons
across seed rounds; see cloud_evidence.json).
"""
from __future__ import annotations

from .agents import seed_knowledge
from .memory_store import LocalMemoryStore, estimate_tokens
from .problems import FAMILIES, LESSONS

_DISTRACTOR_TOPICS = [
    "array index boundary check", "sort order stability",
    "graph visited timing", "dp state transition",
    "hash map counting", "binary search mid overflow",
    "prefix array query", "greedy choice proof",
    "stack monotonic order", "heap top k selection",
    "modulo negative number", "float precision compare",
    "grid neighbor bounds", "union find parent",
    "xor prefix property", "window two pointers",
    "interval overlap merge", "string frequency count",
    "shortest path relaxation", "division rounding",
]
N_DISTRACTORS = 60


def build_noisy_store() -> LocalMemoryStore:
    store = LocalMemoryStore()
    seed_knowledge(store)
    for family, text in LESSONS.items():
        store.memory_promote(
            store.memory_add(text, tags=(family,), owner="reviewer"))
    for i in range(N_DISTRACTORS):
        topic = _DISTRACTOR_TOPICS[i % len(_DISTRACTOR_TOPICS)]
        store.memory_promote(store.memory_add(
            f"General note {i}: remember {topic} and test edge cases "
            f"carefully before submitting.",
            tags=(f"distractor_{i}",), owner="reviewer"))
    return store


def _run_mode(store, query_of) -> dict:
    rows = []
    for family, (_train, transfer) in FAMILIES.items():
        query = query_of(transfer)
        recalled = store.memory_search(query, shared_only=True)
        ranked = [m.tags[0] for m in recalled]
        top3 = recalled[:3]
        rows.append({
            "family": family,
            "top1_hit": ranked[:1] == [family],
            "top3_hit": family in ranked[:3],
            "precision_at_3": (
                ranked[:3].count(family) / len(ranked[:3])
                if ranked[:3] else 0.0),
            "slice_tokens_top3": estimate_tokens(
                "\n".join(m.text for m in top3)) if top3 else 0,
            "ranked_top3": ranked[:3],
        })
    n = len(rows)
    return {
        "top1_hit_rate": sum(r["top1_hit"] for r in rows) / n,
        "top3_hit_rate": sum(r["top3_hit"] for r in rows) / n,
        "mean_precision_at_3":
            sum(r["precision_at_3"] for r in rows) / n,
        "mean_slice_tokens_top3":
            sum(r["slice_tokens_top3"] for r in rows) / n,
        "rows": rows,
    }


def run_robustness() -> dict:
    store = build_noisy_store()
    return {
        "families": len(FAMILIES),
        "distractors": N_DISTRACTORS,
        "symptom_query": _run_mode(store, lambda t: t.search_query),
        "statement_query": _run_mode(
            store, lambda t: f"{t.title}. {t.statement}"),
    }


if __name__ == "__main__" and not __import__("sys").argv[1:]:
    r = run_robustness()
    for mode in ("symptom_query", "statement_query"):
        m = r[mode]
        print(f"{mode}: families={r['families']} "
              f"distractors={r['distractors']} "
              f"top1={m['top1_hit_rate']:.0%} "
              f"top3={m['top3_hit_rate']:.0%} "
              f"precision@3={m['mean_precision_at_3']:.0%} "
              f"slice_top3~{m['mean_slice_tokens_top3']:.0f}tok")


IRRELEVANT_QUERIES = [
    "quantum chromodynamics lattice gauge",
    "how to bake sourdough bread at home",
    "translate this poem into French",
    "stock market opening hours today",
    "best way to train a puppy",
]


def run_gate_robustness() -> dict:
    """Does the relevance gate stop wrong-lesson injection in ONE
    shared noisy datapack (20 lessons + 60 distractors)?

    The Qwen3-30B gate run used a per-family store, so the gate
    injected 16/16 and only conditional framing was exercised; the
    coverage/margin threshold was untested. Here, per query mode, we
    count correct injections, wrong injections (the distraction
    failure mode), and abstentions, against the ungated top-1
    baseline. Local and deterministic; no model calls."""
    from .agents import relevance_gate
    store = build_noisy_store()
    out = {"families": len(FAMILIES), "distractors": N_DISTRACTORS}
    for mode, query_of in (
            ("symptom_query", lambda t: t.search_query),
            ("statement_query", lambda t: f"{t.title}. {t.statement}")):
        rows, correct, wrong, abstain, ungated_wrong = [], 0, 0, 0, 0
        for family, (_train, transfer) in FAMILIES.items():
            query = query_of(transfer)
            ranked = store.memory_search(query, shared_only=True)
            if not ranked or ranked[0].tags != (family,):
                ungated_wrong += 1
            got, info = relevance_gate(store, query)
            if not got:
                abstain += 1
                outcome = "abstain"
            elif got[0].tags == (family,):
                correct += 1
                outcome = "correct"
            else:
                wrong += 1
                outcome = f"wrong:{got[0].tags[0]}"
            rows.append({"family": family, "outcome": outcome,
                         "gate": info})
        out[mode] = {"correct_inject": correct, "wrong_inject": wrong,
                     "abstain": abstain,
                     "ungated_wrong_top1": ungated_wrong, "rows": rows}
    irr = []
    for q in IRRELEVANT_QUERIES:
        got, info = relevance_gate(store, q)
        irr.append({"query": q, "injected": [g.tags[0] for g in got],
                    "gate": info})
    out["irrelevant_queries"] = {
        "n": len(irr),
        "abstained": sum(1 for r in irr if not r["injected"]),
        "rows": irr}
    return out


if __name__ == "__main__" and __import__("sys").argv[1:] == ["gate"]:
    import json
    r = run_gate_robustness()
    for mode in ("symptom_query", "statement_query"):
        m = r[mode]
        print(f"{mode}: correct={m['correct_inject']} "
              f"wrong={m['wrong_inject']} abstain={m['abstain']} "
              f"(ungated wrong top-1={m['ungated_wrong_top1']})")
    print(f"irrelevant: abstained "
          f"{r['irrelevant_queries']['abstained']}/"
          f"{r['irrelevant_queries']['n']}")
    with open("gate_robustness_results.json", "w") as f:
        json.dump(r, f, indent=2)
