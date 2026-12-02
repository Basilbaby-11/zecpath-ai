"""Aggregate agreement and error metrics for simulated AI/manual scores."""
from __future__ import annotations
import statistics

def evaluate_accuracy(results: list[dict]) -> dict:
    if not results:
        raise ValueError("At least one result is required")
    errors=[r["absolute_error"] for r in results]
    deltas=[r["overall_delta"] for r in results]
    exact=sum(1 for e in errors if e < 0.005)
    within_5=sum(1 for e in errors if e <= 5)
    return {
        "sessions_evaluated":len(results),
        "mean_absolute_error":round(statistics.mean(errors),2),
        "mean_signed_error":round(statistics.mean(deltas),2),
        "exact_match_rate_pct":round(exact/len(results)*100,2),
        "within_5_points_rate_pct":round(within_5/len(results)*100,2),
        "inconsistency_count":sum(1 for r in results if r["scoring_inconsistency"]),
        "inconsistency_threshold_points":5.0,
        "interpretation":"Descriptive agreement against synthetic manual reference scores; not validated model accuracy."
    }

def by_candidate_type(results: list[dict]) -> dict:
    groups={}
    for r in results: groups.setdefault(r["candidate_type"],[]).append(r["absolute_error"])
    return {k:{"sessions":len(v),"mean_absolute_error":round(statistics.mean(v),2)} for k,v in sorted(groups.items())}
