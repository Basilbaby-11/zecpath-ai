# Five-Candidate Integrated Interview Simulation Results

All five candidates are fictional. Each was processed through five selected Day 33 questions and the local Day 33–39 orchestration.

| Candidate | Profile | Day 37 HR | Day 38 aptitude | Day 39 summary | Follow-ups | Possible contradictions |
|---|---|---:|---:|---:|---:|---:|
| Ava Morgan (SIM-501) | confident | 86.39 | 88.00 | 87.19 | 5 | 0 |
| Noah Patel (SIM-502) | hesitant | 69.18 | 60.00 | 64.59 | 5 | 0 |
| Mia Chen (SIM-503) | inexperienced | 78.51 | 80.00 | 79.25 | 5 | 0 |
| Liam Brooks (SIM-504) | overqualified | 85.06 | 97.00 | 91.03 | 5 | 0 |
| Ethan Williams (SIM-505) | mixed_evidence | 75.25 | 66.50 | 70.88 | 5 | 1 |

## Observations
- The confident and overqualified synthetic profiles produced higher scores on this particular set of illustrative rubric inputs.
- The hesitant profile's lower scores reflect the supplied relevance, consistency and aptitude ratings and text-based communication heuristics; hesitation itself should not be treated as evidence of lower ability.
- The inexperienced profile demonstrated reasonable academic and learning evidence despite limited industry experience.
- One possible polarity contradiction was flagged in the mixed-evidence candidate's supplied statements. This is a clarification prompt, not a dishonesty finding.

## Validation
- Five distinct candidates processed.
- Five questions processed for each candidate (25 answer records total).
- 16 automated tests passed across the integrated and five-candidate test suites.

## Important limitations
- All candidate profiles, transcripts and reviewer-style scores are synthetic.
- Day 37 relevance/consistency and Day 38 aptitude values are supplied rubric inputs, not independently generated or validated model predictions.
- Day 35 communication and Day 36 signal analysis are heuristic and transcript-based; pause analysis is only possible when word timestamps are supplied.
- This run validates the local pipeline orchestration, not production service deployment, live ASR/LLM operation, fairness or predictive hiring accuracy.
- Scores are not hiring recommendations. A qualified recruiter must review evidence and context.
