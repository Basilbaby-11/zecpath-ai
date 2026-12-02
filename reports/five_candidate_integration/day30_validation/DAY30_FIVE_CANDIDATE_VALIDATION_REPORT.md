# Day 30 – Five Candidate Screening Validation & Optimization

## Benchmark results
- Scenarios: 20
- Target intent inclusion accuracy: 100.00%
- Primary intent accuracy: 90.00%
- Macro F1: 0.8992

## Five-candidate integration
| Candidate | Status | Answers | Day 26 score | Day 29 state |
|---|---:|---:|---:|---|
| candidate_01_strong | COMPLETED | 10 | 84.69 | COMPLETED |
| candidate_02_fresher | COMPLETED | 9 | 82.11 | COMPLETED |
| candidate_03_average | COMPLETED | 7 | 82.19 | COMPLETED |
| candidate_04_weak | COMPLETED | 10 | 84.44 | COMPLETED |
| candidate_05_experienced_hesitant | COMPLETED | 10 | 74.5 | COMPLETED |

## Safety and limitations
- Automatic rejection is disabled; recruiter decision is required.
- The five recordings are synthetic examples, not real applicant evidence.
- The 20 benchmark scenarios use curated illustrative labels, not independent expert annotations.
- Five candidate samples are too small to establish production accuracy, fairness, or generalization.
- Question segmentation and matching require human verification; scoring outputs are provisional.
- Conversation state is replayed offline; no real-time or concurrent voice calls are tested.
- Communication signals such as pace, pauses, filler words or sentiment must not be used as hiring criteria.

## Recommended next steps
- Manually verify question-to-answer mapping for all five candidates.
- Calibrate AI Engineer scoring rubrics against job-related criteria and multiple human reviewers.
- Run larger consented, representative tests across languages and audio conditions.
- Perform a separate concurrency/load test before claiming simultaneous candidate support.
