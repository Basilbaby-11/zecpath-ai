# Summary Scoring and Consistency Rules

Default combined score weights:
- Day 37 HR interview score: 50%
- Day 38 logical reasoning score: 25%
- Day 38 situational judgement score: 25%

All component scores are expected on a 0–100 scale. If one or more components are missing, the generator renormalises the available weights and reports coverage. Missing values are not treated as zero.

Consistency checks are supplied by upstream analysis or human reviewers. The generator surfaces items marked `possible_inconsistency` or `confirmed_inconsistency`; it does not decide whether a discrepancy is deception. Each item should be checked against the full answer context and, where possible, transcript timestamps.

Bands are descriptive labels only: 85+ strong evidence, 70+ good evidence, 50+ developing evidence, below 50 limited evidence. They are not hiring thresholds.
