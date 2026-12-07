# Day 41 — Five Candidate Unified Scoring Simulation

**Data classification: SYNTHETIC TEST DATA — NOT REAL CANDIDATE ASSESSMENTS**

## Test objective
Exercise the repository's actual `UnifiedScoringEngine` with five distinct candidate profiles and all three assessment rounds.

## Weights
- Junior AI Engineer: ATS 35%, Screening 30%, HR Interview 35%
- Python Developer: ATS 40%, Screening 25%, HR Interview 35%

## Results

| Rank | Candidate | Role | ATS | Screening | HR | Unified score | Status |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | Aarav Menon | Junior AI Engineer | 91.00 | 89.00 | 90.00 | **90.05** | READY_FOR_RECRUITER_REVIEW |
| 2 | Meera Joseph | Python Developer | 88.00 | 76.00 | 87.00 | **84.65** | READY_FOR_RECRUITER_REVIEW |
| 3 | Diya Nair | Junior AI Engineer | 84.00 | 82.00 | 86.00 | **84.10** | READY_FOR_RECRUITER_REVIEW |
| 4 | Rohan Thomas | Junior AI Engineer | 73.00 | 85.00 | 68.00 | **74.85** | READY_FOR_RECRUITER_REVIEW |
| 5 | Ishan Kumar | Junior AI Engineer | 62.00 | 65.00 | 72.00 | **66.40** | READY_FOR_RECRUITER_REVIEW |

## Validation
- Five synthetic candidate records processed.
- ATS, screening, and HR scores supplied for every test candidate.
- Role-specific weights applied by the scoring engine.
- Missing-round handling and coverage are reported in the JSON.
- Human review remains mandatory for every candidate.

## Important limitation
This simulation verifies the calculation and output format only. It does not establish real candidate identity mappings and does not validate the scoring weights against hiring outcomes. The scores must not be treated as real assessments or automatic selection/rejection decisions.
