# Day 40 — HR Interview Test Report

## Objective
Test the HR interview evaluation workflow across multiple synthetic interview sessions and candidate response profiles.

## Test coverage
Eight simulated sessions cover four profiles: confident, hesitant, inexperienced, and overqualified. The harness compares supplied simulated AI component scores with independently supplied synthetic manual-reference scores.

## Components evaluated
Communication, behavioral observations, HR interview, logical reasoning, and situational judgement. Overall score weights are defined in `config/simulation_config.json`.

## Interpretation
Metrics are calculated only against the synthetic reference labels in this package. They are not estimates of accuracy on real applicants. No live LLM, speech recognition service, or production Zecpath API is invoked by this harness.
