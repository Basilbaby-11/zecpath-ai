# API Contract and Remaining Production Work

## Suggested service boundary
Wrap `IntegratedInterviewPipeline.process(session_dict)` in the existing Zecpath API layer. Keep the current modules behind a service class rather than importing them directly into route handlers.

## Suggested endpoints
- `POST /interviews/{interview_id}/process-answer`: accept question ID, transcript, timestamps and rubric annotations; return Day 34 follow-up decision plus Day 35/36 evidence.
- `POST /interviews/{interview_id}/finalize`: accept all answer records and aptitude rubric inputs; return Day 37–39 final report.
- `GET /interviews/{interview_id}/report`: retrieve persisted report after authorization.

These are proposed contracts, not implemented HTTP endpoints.

## Before production
1. Connect authenticated interview/session storage.
2. Connect speech-to-text and retain timestamps with consent.
3. Implement a turn-based state manager that presents Day 34 prompts and records follow-up answers.
4. Replace manually supplied relevance/consistency and aptitude ratings with separately validated reviewer/model workflows.
5. Persist source evidence, model/config versions and audit logs.
6. Add privacy, retention, access control and deletion handling.
7. Run blinded human evaluation, inter-rater reliability and fairness testing.
8. Load-test and monitor failures, missing data and score drift.
