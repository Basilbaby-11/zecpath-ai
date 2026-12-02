# Zecpath AI Screening System – Final Technical Documentation (Day 32)

## 1. Purpose and scope

This document describes the integrated screening workflow assembled from the Day 22–31 work and the Day 32 finalization demo. The current deliverable is a local Python screening pipeline with deterministic components, report generation, tests and proposed API contracts. It is not evidence of a deployed production service, live telephony integration, production database migration or an authenticated public API.

## 2. System capabilities

| Stage | Main component | Responsibility | Output |
|---|---|---|---|
| Question definition | `data/day22/` | Role/question-bank assets and category mapping | Questions and category metadata |
| Speech-to-text | `screening_ai/` | Faster-Whisper integration and transcript normalization | Transcript, language, segments and available metadata |
| Edge-case gate | `edge_case_handler/` | Audio/transcript usability, missing answer, mixed-script/language metadata, noise measurements and failure routing | Accept, retry, human review or follow-up decision |
| Answer understanding | `intent_engine/` | Intent classification, entity extraction, off-topic check and completeness validation | Structured answer-understanding result |
| Screening scoring | `screening_scoring/` | Explainable score using available dimensions and configured weights | Question scores, overall score and review reasons |
| Communication signals | `confidence_analysis/` | Descriptive transcript indicators | WPM/filler/pause/sentiment indicators where available |
| Conversation control | `conversation_flow/` | Session state, retries, handoff and safe termination | State transitions and action messages |
| Recruiter reporting | `screening_reports/` | Consolidate transcript, scoring and descriptive signals | JSON/PDF recruiter report |
| Concurrency controls | `orchestration/` | Bounded candidate-session and stage concurrency | Isolated processing sessions |

## 3. End-to-end data flow

1. Backend/workflow layer supplies candidate, application, role, question and authorized audio reference.
2. STT adapter transcribes audio and retains raw transcript and segment metadata.
3. Day 31 edge-case gate checks whether the transcript is usable. A retry, human-review or follow-up decision prevents unsafe scoring.
4. Day 25 Answer Understanding Engine classifies intents, extracts supported entities and validates completeness for accepted turns.
5. Day 26 scoring calculates only assessable dimensions. Missing or unscorable answers are not assigned zero competence scores.
6. Day 27 communication signals, if present, are reported as descriptive context only; they must not be standalone hiring criteria.
7. Day 28 report builder creates an evidence-oriented recruiter report.
8. Recruiter reviews evidence and makes the hiring decision. Automatic rejection remains disabled.

## 4. Decision and safety rules

- Unusable, partial, interrupted, non-candidate or failed-STT turns must not be scored as candidate competence.
- Retries are bounded by the configured per-question limit. Exhausted cases are routed for follow-up rather than repeatedly retried.
- Mixed scripts or conflicting language metadata may require human review. Latin-script transliteration cannot reliably establish Malayalam/Hindi language identity by itself.
- SNR and clipping checks require measurements from an audio capture adapter. Transcript text alone cannot measure background noise.
- ASR confidence is advisory unless calibrated against representative audio.
- A missing answer is missing evidence, not evidence of low ability.
- Screening score is decision support, not a validated psychometric instrument or an automated hiring decision.
- Recruiters retain final decision authority. Automatic rejection is disabled.

## 5. Configuration

Key configuration files:

- `config/intent_config.json`
- `config/screening_scoring_weights.json`
- `config/conversation_flow_config.json`
- `config/confidence_signal_config.json`
- `config/day31_edge_case_policy.json`

Review and version these policies before changing thresholds, scoring weights, retry counts or language routing.

## 6. Local setup and execution

Use Python 3.11 in a virtual environment. Install dependencies from the relevant project requirement files for the features being run. Faster-Whisper and optional semantic-model packages may require additional installation and model downloads.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-day25.txt
```

For optional semantic classification, install `requirements-day25-semantic.txt`. For PDF report output, ensure ReportLab is installed (it is listed in the reporting requirements where applicable).

Run the end-to-end offline demo:

```powershell
python run_day32_finalization_demo.py
```

Run all tests:

```powershell
python -m pytest tests -q
```

Run the edge-case scenario suite:

```powershell
python run_day31_edge_case_tests.py
```

## 7. Generated Day 32 evidence

- `reports/DAY32_LIVE_DEMO_OUTPUT.json`
- `reports/DAY32_SCREENING_AI_EVALUATION_REPORT.md`
- `reports/DAY32_SCREENING_AI_EVALUATION_REPORT.pdf`
- `reports/DAY32_FINALIZATION_TEST_SUMMARY.json`

The demo consumes the supplied `DAY25_REAL_AUDIO_TEST_OUTPUT.json` fixture, passes each transcript through the Day 31 gate, reruns Day 25 understanding on accepted turns, performs Day 26 scoring and creates a Day 28 recruiter report. It does not place a phone call.

## 8. Known limitations and production-readiness gaps

- No production web/API server is included in this Day 32 package; the API contract is documented as a proposed integration interface.
- No authentication, authorization, tenant isolation, secrets management, deployment manifests, observability stack or production SLA is established by the local demo.
- No production PostgreSQL migration or object-storage integration is performed by the demo.
- Live phone provider, microphone capture, TTS playback, consent recording and call recording retention need integration and legal/privacy review.
- SNR/clipping values need trusted measurements from the audio capture layer.
- Romanized Malayalam/Hindi needs suitable language identification or token-level ASR metadata.
- ASR confidence calibration, representative multilingual acoustic testing and realistic concurrency/load testing remain necessary.
- The current three-record sample is an integration smoke test, not a statistically representative candidate evaluation.

## 9. Handover checklist

- [ ] Review environment variables and secrets with the deployment owner; do not commit secrets.
- [ ] Agree API authentication, authorization and tenant boundaries.
- [ ] Approve retention/deletion policy for resumes, audio, transcripts and reports.
- [ ] Apply and review database migrations in a non-production environment.
- [ ] Integrate audio capture, telephony/STT provider and trusted audio-quality measurements.
- [ ] Validate multilingual and noisy-audio scenarios with consented representative recordings.
- [ ] Configure logging, correlation IDs, monitoring, alerting and retry/dead-letter handling.
- [ ] Run security, privacy, accessibility, fairness and load testing.
- [ ] Obtain recruiter/product approval for question banks, scoring rubrics and review workflows.
- [ ] Deploy to staging, conduct user acceptance testing, then obtain explicit production sign-off.

## 10. Ownership boundary

This handover package provides the local screening logic, test evidence, documentation and an offline integration demo. Production operations, API hosting, database deployment, telephony integration, access controls and final hiring-policy approval require the responsible engineering, security, legal/privacy and recruiting owners.
