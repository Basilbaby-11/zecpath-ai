# Day 41 — Cross-round integration audit

## Integration contract
The integration runner joins assessment outputs only by an identical `candidate_id`.
It does not join candidates by row order, candidate profile label, name similarity, or
assumed correspondence between simulation batches.

## Sources discovered in the supplied repository
- Day 37 HR scores: `outputs/five_candidate_full_results.json`, candidate IDs `SIM-501` to `SIM-505`.
- Day 26 screening scores: `reports/five_candidate_integration/**/day26_screening_score.json`,
  candidate IDs `candidate_01_strong`, `candidate_02_fresher`, `candidate_03_average`,
  `candidate_04_weak`, and `candidate_05_experienced_hesitant`.
- ATS scores: no candidate-level ATS output file or resume/JD pair for these candidate IDs
  was present in the supplied ZIP.

Therefore, there are currently no exact HR/screening candidate ID matches and no complete
three-round candidate records. The runner preserves these records separately and leaves
missing scores null. It must not be described as a completed three-round hiring score.

## Supplying ATS scores
Create `outputs/ats_candidate_scores.json` after running the ATS pipeline. A five-record starter template is included as `outputs/ats_candidate_scores.template.json`. Accepted shape:

```json
[
  {"candidate_id": "SIM-501", "ats_score": 82.5},
  {"candidate_id": "SIM-502", "ats_score": 76.0}
]
```

For the current HR group, use exact IDs `SIM-501` to `SIM-505`. A screening starter template is included as `outputs/screening_candidate_scores.template.json`; after rerunning Day 26 screening for those same candidates, save the real results as `outputs/screening_candidate_scores.json`. The runner accepts this canonical-ID screening export in addition to the existing Day 26 batch folder. Use the exact candidate IDs already used by the HR and screening source records.
For each candidate, provide the ATS score produced by the existing ATS engine against
the relevant job description. Do not copy sample scores from unit-test fixtures.

## Running
```powershell
python run_day41_cross_round_integration.py
```

Outputs:
- `outputs/day41_cross_round_scores.json`
- `outputs/day41_cross_round_scores.csv`
- `outputs/day41_cross_round_source_audit.json`

The unified score is a decision-support index, not a hiring probability or an automated
employment decision. Recruiter review remains mandatory.
