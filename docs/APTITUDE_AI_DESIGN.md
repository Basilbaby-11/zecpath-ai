# Aptitude AI Design — Day 38

## Objective
Add cognitive and situational evaluation to the HR interview workflow using structured reasoning questions and workplace scenarios.

## Components
- `AptitudeEngine`: validates, filters and selects questions from a local JSON bank.
- `LogicalReasoningScorer`: converts explicit rubric ratings into a transparent 0–100 score.
- `ScenarioEvaluator`: evaluates situational responses against a workplace judgement rubric.

## Flow
1. Select questions by type and difficulty.
2. Present them to the candidate and capture responses.
3. A trained reviewer or separately validated assessment model assigns rubric ratings.
4. Calculate weighted scores and coverage.
5. Store scores with question IDs and reviewer provenance.

## Scope
This package does not include an LLM, automatically understand free text, measure IQ, or make hiring decisions. Demo ratings are illustrative. Validate job relevance, fairness, accessibility and reliability before operational use.
