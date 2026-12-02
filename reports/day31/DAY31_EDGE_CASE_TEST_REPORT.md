# Day 31 – Edge Case & Failure Handling

## Objective
Improve Zecpath screening stability when speech is unclear, incomplete, mixed-language, noisy or unavailable.

## Implementation delivered
- Audio-quality checks for empty transcripts, short duration metadata, advisory STT confidence and clipping flags.
- Mixed-script detection for Latin, Devanagari and Malayalam writing systems.
- Declared-versus-detected language metadata conflict handling.
- Missing, partial, declined and present answer classification.
- SNR and clipping-measurement checks, without pretending to infer acoustic noise from transcript text.
- Bounded per-question retries, human-review routing and recruiter follow-up for non-retryable STT/provider failures.
- Preservation of previously accepted answers; automatic rejection remains disabled.
- A composed pre-scoring pipeline and configurable policy.

## Deterministic scenario results

| ID | Scenario | Resulting action |
|---|---|---|
| E01 | Clear audio | Accept for screening review |
| E02 | Poor ASR confidence | Retry |
| E03 | Silence / empty transcript | Retry |
| E04 | Partial transcript | Retry |
| E05 | Malayalam-English mixed scripts | Human review |
| E06 | Background noise / low SNR measurement | Retry |
| E07 | Clipped audio | Retry |
| E08 | Conflicting language metadata | Human review |
| E09 | Short answer | Retry |
| E10 | STT service failure | Mark for recruiter follow-up |

### Execution summary
- Deterministic scenarios: **10**
- Accepted for screening review: **1**
- Retry actions: **6**
- Human-review routes: **2**
- Recruiter follow-up routes: **1**
- Automatic rejections: **0**
- Day 31 tests: **19 passed**
- Integrated test suite: **100 passed, 0 failed** (81 existing integrated tests + 19 Day 31 tests)

The acceptance action only permits an answer to proceed to screening review; it does not make a hiring decision.

## Safety behaviour
1. Empty, partial, clipped, or low-quality transcripts are not scored.
2. Retries are bounded per question. When the retry budget is exhausted, the question is marked for recruiter follow-up.
3. Mixed-script transcripts and conflicting language metadata are routed to human review.
4. STT/provider failures do not fabricate candidate answers and do not erase previously accepted answers.
5. Automatic candidate rejection remains disabled.
6. Speech pace, pauses, filler words, accent and sentiment must not be used as standalone hiring criteria.

## Limitations and remaining integration work
- No live microphone or telephony capture was exercised.
- SNR and clipping checks require actual measurements from the audio capture adapter. Transcript text alone cannot detect background noise.
- The current Faster-Whisper adapter does not provide calibrated utterance confidence; any confidence supplied to this policy is advisory only.
- Romanized Malayalam/Hindi cannot reliably be identified from Latin script alone. Stronger coverage requires token-level language metadata or a dedicated language-identification model.
- The new pipeline is a deterministic pre-scoring component. Wiring it into the live call/audio adapter and validating real acoustic conditions remain integration tasks.
- These tests do not establish production acoustic accuracy, language-identification performance, telephony reliability or production throughput.

## Reproduction (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest tests -q
python run_day31_edge_case_tests.py
```

Expected current integrated suite result: `100 passed`.
