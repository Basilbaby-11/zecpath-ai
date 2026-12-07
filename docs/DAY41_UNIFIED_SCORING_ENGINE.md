# Day 41 — Unified Scoring Engine

## Objective
Combine ATS, screening and HR interview results into one explainable cross-round hiring-fit index.

## Formula
For each available round:

`unified_score = sum(score_i * configured_weight_i) / sum(available_weights)`

The configured weights are normalized to 1.0. Missing rounds are excluded, never treated as zero. Score coverage is the sum of the configured weights represented by available scores.

## Default weights
- ATS: 30%
- Screening: 30%
- HR interview: 40%

Role overrides are in `config/unified_scoring_weights.json`. Current examples:
- Junior AI Engineer / AI Engineer: ATS 35%, screening 30%, HR 35%.
- Python Developer: ATS 40%, screening 25%, HR 35%.

These are initial product defaults, not empirically validated hiring weights. Validate and approve them using job-related historical outcomes before production use.

## Status and governance
- `READY_FOR_RECRUITER_REVIEW`: available score coverage meets the configured 60% minimum.
- `INSUFFICIENT_EVIDENCE`: no score or coverage below the minimum.
- Every result has `human_review_required: true`.
- `hiring_fit_percentage` is a score index on a 0–100 scale, not a probability of being hired.
- The engine does not make reject/select decisions.

## API
`POST /api/v1/candidates/unified-score`

Example request:
```json
{
  "candidate_id": "CAND-1001",
  "candidate_name": "Example Candidate",
  "role": "Junior AI Engineer",
  "ats_score": 82.5,
  "screening_score": 76.0,
  "hr_interview_score": 85.0
}
```

## Run
```powershell
python run_day41_unified_scoring.py
python -m pytest tests/test_day41_unified_scoring.py -q
```

The demo intentionally reads the latest `outputs/five_candidate_full_results.json`. That SIM-501–SIM-505 file contains Day 37 HR interview results but no matching ATS or screening scores. The script leaves those scores null and marks coverage as insufficient instead of fabricating scores or joining unrelated candidate IDs. The test suite separately verifies the complete three-round calculation using clearly synthetic test fixtures.

## Files
- `unified_scoring/engine.py`
- `config/unified_scoring_weights.json`
- `run_day41_unified_scoring.py`
- `tests/test_day41_unified_scoring.py`
- `docs/DAY41_UNIFIED_SCORING_ENGINE.md`
