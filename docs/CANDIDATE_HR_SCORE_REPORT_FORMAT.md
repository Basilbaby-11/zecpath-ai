# Candidate HR Score Report Format

The engine emits JSON with the following structure:

```json
{
  "candidate_id": "CAND-001",
  "interview_id": "INT-001",
  "overall_score": 82.5,
  "rating_label": "GOOD_EVIDENCE",
  "question_count": 3,
  "answered_question_count": 3,
  "coverage_percent": 100.0,
  "component_averages": {
    "answer_relevance": 85.0,
    "communication": 80.0,
    "confidence_evidence": 75.0,
    "consistency": 90.0
  },
  "question_scores": [],
  "scoring_weights": {},
  "normalization_method": "Equal mean of per-question weighted scores",
  "interpretation_notes": []
}
```

Each question includes its component scores, weighted contributions, evidence notes, and missing components. The actual generated sample report is in `outputs/sample_candidate_hr_score_report.json`.

## Interpretation
Always review the component-level evidence, missing-data list, and coverage before interpreting the overall score. Do not treat the rating label as an automatic shortlist/reject decision.
