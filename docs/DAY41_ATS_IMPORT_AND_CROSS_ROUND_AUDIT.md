# Day 41 ATS Results Import and Cross-Round Integration Audit

## Imported source
- Pipeline: `day13_ats_scoring`
- Generated ATS scores: 100
- Unique ATS candidate IDs: 10
- Unique job/role records: 10
- Score scale: 0–100

The file is normalized into `outputs/ats_candidate_scores.json`. Role-level summary is available in `outputs/day41_ats_role_summary.csv`.

## Join safety
The imported ATS candidate IDs use the `CAND-*` namespace. Existing HR interview records use `SIM-501` through `SIM-505`. Existing screening records use names such as `candidate_01_strong` through `candidate_05_experienced_hesitant`.

There are zero exact candidate-ID matches between these source groups. The ATS upload also contains multiple job-role scores per candidate (10 candidate IDs x 10 job roles), so an ATS score must be selected for the same job/application before it can be combined.

No name/order-based or inferred identity join has been made. The imported ATS scores are retained as independent ATS records pending a verified crosswalk and matching job/application context.

## Required next input
Complete `outputs/day41_candidate_id_crosswalk_template.csv` only using a verified mapping from the source systems. Include the application/job association. Do not map by row order.
