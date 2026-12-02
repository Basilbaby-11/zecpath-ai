# Five-candidate integrated simulation

## Scope
Five fictional candidates were run through the same local Days 33–39 integration pipeline. Each candidate answered five approved questions selected from the Day 33 question bank.

Profiles: confident, hesitant, inexperienced, overqualified, and mixed evidence.

## Pipeline
Day 33 question selection -> Day 34 follow-up decisions -> Day 35 communication analysis -> Day 36 observable behavioral signals -> Day 37 HR scoring -> Day 38 aptitude scoring -> Day 39 recruiter summary.

## Inputs and interpretation
Day 35 and Day 36 operate on synthetic transcripts. Day 37 answer relevance and consistency values are explicitly supplied illustrative rubric inputs; confidence evidence is represented as a four-part answer-evidence rubric. Day 38 ratings are also supplied synthetic reviewer-style ratings. These are not ground-truth labels or validated AI model predictions.

## Outputs
- `outputs/five_candidate_full_results.json`: complete result from every stage for each candidate.
- `outputs/five_candidate_comparison.csv`: side-by-side scores and counts.
- `outputs/five_candidate_comparison.json`: compact comparison in JSON.

## Limitations
All candidates and inputs are fictional. This run validates local orchestration and report generation, not production accuracy, fairness, live audio, speech recognition, LLM inference, or recruiter UI delivery. Hesitation, pauses, repetition, sentiment and possible contradictions must not be interpreted as psychological traits or dishonesty. Human review is required.
