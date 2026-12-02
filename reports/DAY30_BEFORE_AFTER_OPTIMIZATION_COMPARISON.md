# Zecpath Screening – Before vs After Optimization

## Purpose

This report records the changes made in the Day 30 screening optimization and separates verified post-optimization measurements from pre-optimization values that were not captured.

## Executive summary

The Day 30 work improves intent vocabulary coverage, reduces a known salary-intent false-trigger risk, introduces conservative candidate routing, and preserves safe conversation recovery.

The original Day 30 regression snapshot passed **75 tests**. After packaging Day 22–23 assets, adding four cross-file contract checks, and adding two concurrency tests, the integrated package passes **81 tests**.

On the supplied 20-scenario curated synthetic benchmark, the optimized implementation reports:

- **90.00% primary-intent accuracy**
- **89.92% macro F1**
- **100.00% target-intent inclusion accuracy**
- **100.00% agreement with the benchmark's manually assigned illustrative routes**

A numerical pre-optimization score cannot be reported from this archive: it contains the optimized implementation and its output report, but no frozen pre-optimization code snapshot or baseline run output. Do not interpret missing baseline values as zero or as evidence of a measured improvement percentage.

## Change comparison

| Area | Before optimization (documented prior limitation / behavior) | After optimization (verified in supplied code/report) | Evidence / status |
|---|---|---|---|
| Intent vocabulary | Narrower phrase coverage was identified as a limitation for technology, employment, availability and compensation wording. | Expanded keyword coverage across AI/ML tools, software technologies, employment history, availability and compensation. | Documented in Day 30 optimization report; optimized classifier is in `intent_engine/`. |
| Salary intent false triggers | Generic standalone `expect` could trigger salary intent in unrelated statements. | Removed bare `expect` as a salary-intent trigger; salary context is required. | Regression test `test_salary_classifier_does_not_fire_on_generic_expect` passes. |
| Candidate routing | Earlier routing needed explicit conservative handling for incomplete, unknown and low-scoring responses. | Default review threshold is 65; missing information goes to follow-up; unknown intents and low scores go to human review. | `screening_optimization/evaluator.py`; Day 30 report. |
| Automatic rejection | Risk of a low score being treated as a rejection was addressed as a safety requirement. | Automatic rejection is disabled; recruiter retains final decision authority. | Tests verify low scores and unknown intents route to human review, never automatic rejection. |
| Conversation recovery | Silence, confusion and repeated-answer recovery needed to be exercised end-to-end. | Bounded retries, rephrasing, duplicate-answer handling, candidate-requested human handoff and safe technical-error handling are retained. | Day 30 simulated-call report: 2 offline calls completed, 5 accepted answers, 3 recovery events. |
| Intent benchmark | No frozen pre-optimization benchmark result is included in this archive. | 20 curated synthetic scenarios: target-intent inclusion accuracy 100%; primary-intent accuracy 90%; macro F1 89.92%. | Verified in `reports/DAY30_SCREENING_SYSTEM_TEST_REPORT.json`. |
| Routing benchmark | No frozen pre-optimization route-agreement result is included. | 100% agreement with the benchmark's manually assigned illustrative routes. | Verified in Day 30 JSON/Markdown report; not independent recruiter validation. |
| Regression tests | No pre-optimization test count/result is included in this archive. | Original Day 30 snapshot: 75 passed. Integrated Day 22–30 package: 81 passed. | Latest integrated-package test run: `python -m pytest tests -q` → 81 passed. |
| Concurrency / load | No measured pre-optimization concurrency baseline is included. | Added bounded async orchestration; synthetic runs completed 5/5 and 10/10 candidate sessions with unique session IDs and isolated candidate payloads. | `run_parallel_candidate_load_test.py` and `reports/DAY30_PARALLEL_CANDIDATE_SIMULATION.json`. Synthetic only; real audio/Faster-Whisper/API/database load remains unmeasured. |

## Optimization techniques used

The Day 30 optimization focused on improving the reliability, accuracy and safety of the AI screening workflow. The changes were primarily rule-based, configuration-based and orchestration-based; they did not involve retraining the underlying machine-learning models.

| Technique | Implementation | Purpose |
|---|---|---|
| Intent vocabulary expansion | Expanded keywords and phrases for AI/ML tools, software technologies, employment, availability and compensation. | Recognize a wider range of candidate responses. |
| Regex refinement | Removed the generic standalone `expect` trigger from the salary-intent pattern. | Reduce false-positive salary classification. |
| Context-aware intent detection | Retained salary-related terms that provide meaningful compensation context. | Avoid classifying unrelated statements as salary expectations. |
| Threshold-based routing | Configured a default review threshold of 65. | Identify responses requiring additional review. |
| Human-in-the-loop evaluation | Unknown intents and low-scoring or incomplete responses are routed for human review or follow-up. | Prevent uncertain automated decisions from becoming final hiring decisions. |
| Safe decision handling | Disabled automatic rejection. | Keep final candidate-selection authority with recruiters. |
| State-machine optimization | Retained bounded retries, rephrasing, duplicate-answer handling and candidate-requested human handoff. | Improve conversation continuity and recovery. |
| Asynchronous orchestration | Introduced bounded candidate sessions and separate concurrency limits for STT and analysis stages. | Control resource usage and isolate candidate processing. |
| Regression testing | Added tests for salary false triggers, routing, recovery and cross-file contracts. | Detect regressions when components change. |
| Synthetic benchmark evaluation | Evaluated 20 curated test scenarios. | Measure post-optimization intent and routing behaviour. |

## Technical explanation of the changes

### 1. Intent classification

**Before:** The classifier had narrower phrase coverage. A generic word such as `expect` could incorrectly activate salary intent.

**After:** The vocabulary was expanded, and the standalone `expect` trigger was removed from the salary pattern.

Example:

- Candidate response: "I expect to learn quickly and contribute to the team."
- Previous risk: Incorrect salary-intent classification.
- Optimized behaviour: The generic word `expect` alone no longer triggers salary intent.

**Benefit:** More reliable intent detection and fewer unnecessary salary-related follow-ups.

### 2. Candidate scoring and routing

**Before:** Incomplete, unknown and low-scoring responses needed clearer routing rules.

**After:** The system uses a review threshold of 65, routes missing information for follow-up, and sends unknown or low-scoring cases to human review.

**Benefit:** The screening workflow becomes more conservative and avoids treating an uncertain score as a final hiring decision.

### 3. Conversation flow optimization

**Before:** Recovery scenarios needed more systematic testing.

**After:** The conversation workflow supports:

- Bounded retry attempts.
- Question rephrasing.
- Duplicate-answer handling.
- Candidate-requested human assistance.
- Safe handling of technical errors.

**Benefit:** The candidate conversation can recover from common problems without repeatedly asking the same question indefinitely.

### 4. Asynchronous processing and concurrency

**Before:** Concurrent candidate processing needed explicit resource and session-isolation checks.

**After:** Bounded asynchronous orchestration was introduced with configured limits:

| Processing stage | Configured limit |
|---|---:|
| Candidate sessions | 5 |
| STT workers | 1 |
| Analysis workers | 2 |

Synthetic concurrency tests were added for 5 and 10 candidate-session submissions.

**Benefit:** The orchestration layer can control concurrent work and check candidate-data isolation. These results do not establish real Faster-Whisper throughput or production capacity.

### 5. Testing and evaluation

The integrated package reports:

| Metric | Result | Scope |
|---|---:|---|
| Integrated regression tests | **81 passed** | Integrated Day 22–30 test suite |
| Curated benchmark scenarios | 20 | Synthetic, human-labelled test cases |
| Target-intent inclusion accuracy | 100.00% | Expected intent appears among predicted intents |
| Primary-intent accuracy | 90.00% | First predicted intent matches label |
| Macro F1 | 89.92% | Across benchmark intent classes |
| AI vs human-authored route agreement | 100.00% | Illustrative manually assigned route labels |

## Verified post-optimization measurements

| Metric | Result | Test scope |
|---|---:|---|
| Curated benchmark scenarios | 20 | Synthetic, human-labelled test cases |
| Target-intent inclusion accuracy | 100.00% | Expected intent appears among predicted intents |
| Primary-intent accuracy | 90.00% | First predicted intent matches label |
| Macro F1 | 89.92% | Across benchmark intent classes |
| AI vs human-authored route agreement | 100.00% | Illustrative manually assigned route labels |
| Offline simulated calls completed | 2 / 2 | Deterministic simulation; no real calls placed |
| Accepted simulated answers | 5 | Two simulated calls |
| Recovery events | 3 | Silence/confusion/repeated-answer paths |
| Regression tests (Day 30 snapshot) | 75 passed | Original supplied Day 24–30 suite before adding Day 22–23 asset checks and concurrency tests |
| Regression tests (integrated package) | **81 passed** | Original 75 Day 24–30 tests + 4 Day 22–23 asset checks + 2 concurrency tests |
| Existing sample screening score | 80.11 / 100 | Three-answer smoke-test sample, not a cohort metric |

## What these results do and do not prove

- The 20-scenario benchmark is a software regression benchmark, not production hiring validation.
- The 100% route agreement is agreement with curated illustrative labels, not an independent audit by multiple recruiters.
- The real Day 25–27 sample has only three candidate answers and is a smoke test, not representative validation.
- No automatic rejection is performed. Recruiters must make final decisions.
- Sentiment, pauses, filler words and speaking pace are descriptive signals only and must not rank or reject candidates.
- A synthetic orchestration test now completes 5 and 10 concurrent candidate-session submissions with no cross-candidate payload leakage and bounded stage concurrency. It does not use real audio, Faster-Whisper, a live API server or a database, so it is not a real audio/STT capacity benchmark; CPU/RAM profiles, P50/P95 latency and production throughput remain unmeasured.
- The newly added Day 22–23 assets are packaged and cross-checked; this does not mean the Day 23 SQL baseline has been migrated or the question bank has been wired into a production runtime loader.

## Next benchmark required for a true numerical before/after comparison

1. Freeze the pre-optimization revision and the optimized revision.
2. Run the exact same benchmark cases, machine, dependencies and configuration against both revisions.
3. Record per-intent precision, recall, F1, primary accuracy, route agreement and false-trigger counts.
4. Run 1, 5, 10 and 20 concurrent candidate sessions with realistic audio lengths; record completed sessions, failures, throughput, P50/P95 latency, STT queue wait, CPU and peak RAM.
5. Publish raw outputs and environment details alongside the comparison. Do not compare results from different datasets or hardware as if they were a controlled experiment.

## What to tell your team lead

I completed the Day 30 optimization and integration work for the Zecpath AI screening system.

The main objective was to improve intent classification, reduce false triggers, make candidate routing safer and strengthen conversation handling.

The key technical improvements were:

1. **Intent classification:** Expanded the vocabulary for AI/ML technologies, software skills, employment history, availability and compensation-related responses.
2. **Regex optimization:** Refined salary-intent detection by removing the generic `expect` trigger, reducing incorrect salary classifications.
3. **Candidate routing:** Implemented conservative threshold-based routing, with a default review threshold of 65. Incomplete or unknown responses are directed to follow-up or human review.
4. **Human-in-the-loop decisions:** Disabled automatic rejection so recruiters retain final decision authority.
5. **Conversation optimization:** Improved recovery handling through bounded retries, question rephrasing, duplicate-answer detection, human handoff and technical-error handling.
6. **Asynchronous orchestration:** Added bounded candidate-session processing and concurrency controls, with synthetic tests for candidate isolation.

For evaluation, the optimized implementation achieved 90% primary-intent accuracy, 89.92% macro F1 and 100% target-intent inclusion accuracy on a 20-scenario synthetic benchmark.

The integrated project currently passes 81 regression tests.

I also tested simulated conversation recovery and synthetic concurrent candidate-session processing. These tests validate software behaviour, but real production audio/STT throughput and API/database load testing are still pending.

One limitation is that a frozen pre-optimization benchmark was not available, so I cannot claim a measured percentage improvement over the original implementation. The current results represent verified post-optimization performance.

Overall, the optimization focused on making the screening system more reliable, resource-controlled and safer for recruiter-assisted candidate evaluation.

## Questions your team lead may ask

| Possible question | Suggested answer |
|---|---|
| Did you train a new ML model? | No. The main Day 30 improvements were rule-based, configuration-based and orchestration-based. |
| What was the most important fix? | Removing the generic `expect` salary trigger to reduce false-positive intent classification. |
| How is candidate safety handled? | Automatic rejection is disabled, and uncertain cases go to human review. |
| Is the 90% accuracy production accuracy? | No. It is measured on 20 curated synthetic scenarios. |
| Does concurrency testing prove production scalability? | No. It validates synthetic asynchronous orchestration and candidate isolation. |
| What remains to be done? | A controlled before/after benchmark, realistic audio load testing, CPU/RAM profiling, latency measurements and production API/database integration testing. |

## Reproduction commands

Run these from the project root in the activated Python virtual environment:

```bash
python -m pytest tests -q
# Expected integrated-package result: 81 passed

python run_day30_simulated_calls.py
python run_parallel_candidate_load_test.py
python run_day30_screening_optimization.py
```

Check that each script exists in your project before running it. The expected test count above reflects the reported integrated-package run; rerun the suite to verify the current checkout.
