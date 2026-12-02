# Accuracy Evaluation

## Metrics
- Mean absolute error (MAE): mean absolute difference between AI overall score and manual reference overall score.
- Mean signed error: average AI-minus-manual score difference; positive means over-scoring.
- Exact match rate: percentage with zero rounded score difference.
- Within-five-points rate: percentage whose absolute difference is at most five points.
- Inconsistency: a session is flagged when absolute overall difference is at least five points.

## Component comparison
The session CSV and JSON outputs also retain per-component deltas. Review those deltas to identify whether disagreements originate in communication, behavioral, HR, logical reasoning, or situational judgement scoring.

## Important
The manual references in this demo are synthetic, illustrative labels. A real accuracy study requires blinded human annotations, at least two reviewers, adjudication rules, a representative consented dataset, and subgroup/fairness analysis.
