# Day 32 – Screening AI Evaluation Report

## Execution summary

- Candidate ID: `DAY32_DEMO_CANDIDATE_001`
- Application ID: `DAY32_DEMO_APPLICATION_001`
- Role: AI Engineer
- Input transcript records: 5
- Edge-case accepted for screening review: 5
- Edge-case retry/review/follow-up: 0
- Scored questions: 5
- Screening score: 86.38
- Screening status: `REVIEW_REQUIRED`
- Human review required: `True`

## Edge-case decisions

| Question | Action | Scoreable | Reason |
|---|---|---:|---|
| candidate_01_strong | accept_for_screening_review | True | quality_checks_passed |
| candidate_02_fresher | accept_for_screening_review | True | quality_checks_passed |
| candidate_03_average | accept_for_screening_review | True | quality_checks_passed |
| candidate_04_weak | accept_for_screening_review | True | quality_checks_passed |
| candidate_05_experienced_hesitant | accept_for_screening_review | True | quality_checks_passed |

## Question-level scoring

| Question | Status | Score | Human review |
|---|---|---:|---|
| candidate_01_strong | scored | 82.5 | True |
| candidate_02_fresher | scored | 82.5 | True |
| candidate_03_average | scored | 82.5 | True |
| candidate_04_weak | scored | 92.19 | True |
| candidate_05_experienced_hesitant | scored | 92.19 | True |


## Evaluation interpretation

This is an integration smoke test using the supplied Day 25 transcript fixture. It demonstrates the software hand-off between Day 31 edge-case checks, Day 25 answer understanding, Day 26 scoring and Day 28 recruiter-report generation.

It is **not** a live telephony demonstration, production deployment, validated hiring assessment, or measure of model accuracy. Missing/unusable turns are not converted to zero competence scores. The scoring result is decision support only; recruiters retain final decision authority. Communication-style indicators must not be used as standalone hiring criteria.

## Reproduction

```powershell
python run_day32_finalization_demo.py
python -m pytest tests -q
```

## Output files

- `reports/DAY32_LIVE_DEMO_OUTPUT.json`
- `reports/DAY32_SCREENING_AI_EVALUATION_REPORT.pdf`
- `reports/DAY32_SCREENING_AI_EVALUATION_REPORT.md`
