# Days 33–39 Unified Interview Pipeline

## Implemented flow
1. **Day 33 — Question bank:** loads the approved JSON question bank and filters by role family and experience band. The supplied Day 33 archive contains the question bank/configuration/tests but no executable engine module; `src/question_bank_adapter.py` is the integration adapter over the existing bank.
2. **Day 34 — Dynamic follow-up:** evaluates each supplied answer and returns a follow-up prompt/decision and conversation state. This package returns the prompt; a live interview UI must present it, collect the follow-up answer, and call the engine again.
3. **Day 35 — Communication scoring:** runs transcript-based communication heuristics for each answer.
4. **Day 36 — Behavioral signals:** detects observable uncertainty phrases, repeated words, timestamp gaps, lexicon sentiment and possible explicit polarity conflicts. These are not psychological or dishonesty findings.
5. **Day 37 — HR interview scoring:** combines supplied answer-relevance and consistency rubric ratings with Day 35 communication and answer-evidence rubric scores.
6. **Day 38 — Aptitude:** scores supplied logical-reasoning and situational-judgement rubric ratings.
7. **Day 39 — Recruiter summary:** combines Day 37 HR score and Day 38 aptitude scores, then generates structured JSON and Markdown output.

## Data contract
`data/sample_integrated_interview.json` is the canonical example. Each response contains:
- Day 33 `question_id`
- transcript
- `answer_relevance_score` and `consistency_score` (reviewer/upstream supplied 0–100 values)
- `confidence_evidence` / `response_evidence` rubric flags
- optional `word_timestamps` for Day 36 pause analysis
- optional `related_statements` for possible contradiction analysis

Aptitude scores require rubric ratings in `aptitude.logical_ratings` and `aptitude.scenario_ratings`.

## Run
`python examples/run_integrated_interview.py`
`python -m unittest discover -s tests -v`

## Current integration boundary
This is a unified local Python orchestration of the previously generated standalone modules. It does not connect to a deployed Zecpath API/database, audio/ASR service, LLM, recruiter UI, queue, or authentication system. Day 34 follow-ups are generated but not interactively delivered. Day 37 relevance/consistency and Day 38 aptitude ratings are supplied inputs, not inferred by this orchestrator. Human review remains mandatory.
