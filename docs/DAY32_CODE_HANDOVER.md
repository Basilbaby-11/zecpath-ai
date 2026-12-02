# Day 32 – Code and Logic Handover

## What is handed over

- Local screening pipeline components from Days 22–31.
- Day 31 edge-case safety gate and policy configuration.
- Day 32 end-to-end orchestration demo (`run_day32_finalization_demo.py`).
- Recruiter report generation through the existing report builder.
- Proposed API contracts and integration guidance.
- Test suite and generated demonstration/evaluation artifacts.

## Main entry points

| File | Use |
|---|---|
| `run_day32_finalization_demo.py` | Offline end-to-end screening demo |
| `run_day31_edge_case_tests.py` | Day 31 deterministic edge-case scenario suite |
| `run_day30_simulated_calls.py` | Offline conversation simulation |
| `run_day26_screening_test.py` | Score Day 25 batch output |
| `run_day28_screening_report.py` | Generate recruiter report from existing stage outputs |

## Pipeline invocation order

`Day 24 STT/transcript` → `Day 31 edge-case gate` → `Day 25 answer understanding` → `Day 26 screening scoring` → `Day 28 recruiter report`.

Day 29 conversation control governs interaction state, retry and handoff behaviour. Day 27 indicators are optional descriptive context and are not standalone selection criteria.

## Demo command

```powershell
python run_day32_finalization_demo.py
```

Optional arguments:

```powershell
python run_day32_finalization_demo.py --input DAY25_REAL_AUDIO_TEST_OUTPUT.json --candidate-id DEMO-001 --application-id APP-001 --role "AI Engineer"
```

## Test command

```powershell
python -m pytest tests -q
```

## Handover caveat

This is a code-and-logic handover of the local implementation. It is not a production deployment handover: HTTP routes, authentication, authorization, production database/object storage, telephony, monitoring, infrastructure and operational ownership must be integrated and signed off separately.
