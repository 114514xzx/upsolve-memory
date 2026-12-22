"""Structured attempt statistics for the Upsolve Memory pipeline.

This is the local stand-in for the datapack's structured-stats leg.
Meko Cloud exposes no raw SQL/Postgres tool (checked 2026-12-21 via
list-tools: the structured candidates are `project_stats` for project
totals and the `selflearning_*` family for search quality, neither
allowlisted yet), so attempt/tag statistics are computed here from
pipeline records and can later be mirrored into the datapack as an
artifact or KB document without changing the report shape.

Records are plain dicts: {"family", "problem", "mode", "passed"}
where mode is "train", "transfer_off" or "transfer_on".
"""
from __future__ import annotations

from collections import Counter, defaultdict

MODES = ("train", "transfer_off", "transfer_on")


def family_stats(records: list[dict]) -> dict:
    """Per-family pass counts/rates for each attempt mode."""
    by_family: dict[str, dict] = {}
    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        grouped[r["family"]].append(r)
    for family, rows in grouped.items():
        entry = {}
        for mode in MODES:
            mode_rows = [r for r in rows if r["mode"] == mode]
            passed = sum(1 for r in mode_rows if r["passed"])
            entry[mode] = {
                "attempts": len(mode_rows),
                "passed": passed,
                "pass_rate": passed / len(mode_rows) if mode_rows else 0.0,
            }
        entry["attempts"] = len(rows)
        entry["passed"] = sum(1 for r in rows if r["passed"])
        by_family[family] = entry
    return by_family


def mistake_distribution(records: list[dict]) -> dict:
    """Where failures concentrate: failed attempts per family/mode.

    This is the Coach's weak-tag view: families ranked by how often
    agents still fail them, split by whether memory was consulted.
    """
    failed = Counter(r["family"] for r in records if not r["passed"])
    failed_by_mode = {
        mode: dict(Counter(r["family"] for r in records
                           if not r["passed"] and r["mode"] == mode))
        for mode in MODES
    }
    total_failed = sum(failed.values())
    return {
        "total_failed_attempts": total_failed,
        "by_family": dict(failed.most_common()),
        "share_by_family": {
            fam: (count / total_failed if total_failed else 0.0)
            for fam, count in failed.most_common()
        },
        "by_mode": failed_by_mode,
        "families_never_failed_with_memory": sorted(
            {r["family"] for r in records}
            - {r["family"] for r in records
               if not r["passed"] and r["mode"] == "transfer_on"}),
    }


def token_savings(mean_slice_tokens: float,
                  mean_full_tokens: float) -> dict:
    """Retrieved-slice vs full-datapack prompt cost."""
    saved = mean_full_tokens - mean_slice_tokens
    return {
        "mean_slice_tokens": mean_slice_tokens,
        "mean_full_context_tokens": mean_full_tokens,
        "mean_tokens_saved": saved,
        "savings_pct": (saved / mean_full_tokens * 100
                        if mean_full_tokens else 0.0),
        "full_to_slice_ratio": (mean_full_tokens / mean_slice_tokens
                                if mean_slice_tokens else 0.0),
    }


def summarize(records: list[dict], benchmark: dict) -> dict:
    """Full stats block embedded in the pipeline report."""
    overall = {}
    for mode in MODES:
        rows = [r for r in records if r["mode"] == mode]
        passed = sum(1 for r in rows if r["passed"])
        overall[mode] = {
            "attempts": len(rows),
            "passed": passed,
            "pass_rate": passed / len(rows) if rows else 0.0,
        }
    return {
        "records": len(records),
        "overall_by_mode": overall,
        "by_family": family_stats(records),
        "mistake_distribution": mistake_distribution(records),
        "token_savings": token_savings(
            benchmark["mean_slice_tokens"],
            benchmark["mean_full_context_tokens"]),
    }


def format_stats(stats: dict) -> str:
    lines = ["attempt statistics (structured-stats leg):"]
    for mode in MODES:
        o = stats["overall_by_mode"][mode]
        lines.append(f"  {mode}: {o['passed']}/{o['attempts']} "
                     f"({o['pass_rate']:.0%})")
    dist = stats["mistake_distribution"]
    lines.append(f"  failed attempts: {dist['total_failed_attempts']} "
                 f"across {len(dist['by_family'])} families; "
                 f"with memory on, failures in "
                 f"{len(dist['by_mode']['transfer_on'])} families")
    tok = stats["token_savings"]
    lines.append(f"  tokens: slice ~{tok['mean_slice_tokens']:.0f} vs "
                 f"full ~{tok['mean_full_context_tokens']:.0f} "
                 f"({tok['savings_pct']:.1f}% saved, "
                 f"{tok['full_to_slice_ratio']:.1f}x smaller)")
    return "\n".join(lines)
