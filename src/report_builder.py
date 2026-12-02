"""Build recruiter-facing simulation report and recommendations."""
def build_report(results, metrics, group_metrics):
    flags=[{
        "session_id":r["session_id"],"candidate_type":r["candidate_type"],
        "absolute_error":r["absolute_error"],"delta":r["overall_delta"],
        "component_deltas":r["component_deltas"]
    } for r in results if r["scoring_inconsistency"]]
    recommendations=[
        "Review every session where AI and manual overall scores differ by more than 5 points.",
        "Calibrate rubric anchors with at least two independent human reviewers and measure inter-rater agreement.",
        "Investigate component-level error patterns before changing overall score weights.",
        "Validate question difficulty and scoring consistency across candidate response styles; do not penalise hesitation or communication style unless directly job-related.",
        "Run the same test set through the actual integrated Days 33–39 services before describing this simulation as an end-to-end production test."
    ]
    return {
        "report_title":"Day 40 — HR Interview Simulation Test Report",
        "scope":"Synthetic prototype simulation; not a live production system test.",
        "summary_metrics":metrics,
        "candidate_type_comparison":group_metrics,
        "session_results":results,
        "scoring_inconsistencies":flags,
        "improvement_recommendations":recommendations,
        "conclusion":"The simulation demonstrates the test and comparison workflow. Its agreement metrics describe only the supplied synthetic cases and must not be presented as real-world model accuracy."
    }
