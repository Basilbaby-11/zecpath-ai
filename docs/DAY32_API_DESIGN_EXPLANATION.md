# Day 32 – API Design Explanation

## Status

The endpoints below are **proposed API contracts for backend integration**. The current Day 32 package demonstrates the Python screening pipeline locally; it does not include a deployed HTTP server implementing these endpoints.

## Design principles

- Backend remains the system of record for identity, authorization, candidate/application state and recruiter workflow.
- AI services receive stable IDs and authorized object references rather than unrestricted file paths.
- Use synchronous requests for validation and status reads; use asynchronous jobs for long-running audio transcription and screening.
- Every request should carry a correlation/request ID and idempotency key where retries could create duplicate jobs.
- Return structured status and error codes. Never silently convert missing/failed outputs to zero scores.
- Store large audio artifacts in private object storage; store metadata, status and structured results in PostgreSQL.

## Proposed endpoints

| Method | Endpoint | Purpose | Expected response |
|---|---|---|---|
| POST | `/v1/screening-sessions` | Create a screening session after backend authorization and consent checks | `201 Created`, session ID |
| POST | `/v1/screening-sessions/{session_id}/audio-jobs` | Submit an authorized audio object reference for asynchronous processing | `202 Accepted`, job ID |
| GET | `/v1/screening-jobs/{job_id}` | Read processing status | `200 OK`, queued/processing/completed/failed |
| GET | `/v1/screening-sessions/{session_id}/result` | Retrieve structured screening result for an authorized recruiter | `200 OK`, result and review status |
| POST | `/v1/screening-sessions/{session_id}/human-review` | Record recruiter review/handoff workflow action | `202 Accepted` or `200 OK` per backend policy |

## Suggested audio-job request

```json
{
  "candidate_id": "CAND-1001",
  "application_id": "APP-2001",
  "job_id": "JOB-3001",
  "audio_object_ref": "private-object-reference",
  "language_hint": "en",
  "question_id": "Q-01",
  "consent_reference": "CONSENT-4001",
  "idempotency_key": "client-generated-unique-key"
}
```

Do not expose a raw public storage URL. The backend must authorize the object reference and validate consent before enqueueing.

## Suggested asynchronous response

```json
{
  "job_id": "SCREEN-JOB-5001",
  "session_id": "SCREEN-SESSION-6001",
  "status": "queued",
  "correlation_id": "REQ-7001"
}
```

## Suggested completed result shape

```json
{
  "session_id": "SCREEN-SESSION-6001",
  "candidate_id": "CAND-1001",
  "application_id": "APP-2001",
  "status": "review_required",
  "screening_score": 80.11,
  "score_scale": "0-100",
  "human_review_required": true,
  "automatic_rejection": false,
  "question_results": [],
  "edge_case_actions": [],
  "report_reference": "private-report-object-reference",
  "versions": {
    "stt": "provider/model version",
    "intent_engine": "configured version",
    "scoring_policy": "configured version",
    "edge_case_policy": "configured version"
  }
}
```

The score shown is illustrative and should not be interpreted as a universal API default. Real responses must be generated from the session's actual processing results.

## Error response contract

```json
{
  "error": {
    "code": "STT_PROVIDER_UNAVAILABLE",
    "message": "Speech processing is temporarily unavailable.",
    "retryable": true,
    "correlation_id": "REQ-7001"
  }
}
```

Recommended handling:

| Failure | Handling |
|---|---|
| Invalid request/schema | `400` or `422`; do not retry unchanged input |
| Missing/unauthorized audio reference | `404` or `403`; no processing |
| Duplicate idempotency key | Return existing job/session result |
| Temporary STT/provider outage | `503`; bounded retry with backoff; preserve accepted answers |
| Processing timeout | Keep job state visible; do not create duplicate work |
| Partial/unusable transcript | Mark question for retry/review/follow-up; do not score it |
| Unexpected internal failure | `500`; safe error code, correlation ID, protected logs |

## Security and operational requirements

1. Authenticate every caller and authorize candidate/application/session access at the backend.
2. Apply tenant isolation and role-based access for candidate and recruiter data.
3. Use TLS in transit and encryption at rest for audio, transcripts and reports.
4. Keep secrets in a secrets manager/environment injection, never in source control.
5. Validate file type, size, duration and object ownership before processing.
6. Use signed, short-lived storage access where required; never log signed URLs or raw sensitive transcripts unnecessarily.
7. Apply explicit consent, retention and deletion rules to audio and derived artifacts.
8. Add rate limits, queue limits, timeouts, bounded retries, idempotency and dead-letter handling.
9. Log correlation IDs, state transitions, model/policy versions and operational errors without exposing unnecessary personal data.
10. Restrict screening results to authorized recruiters; final decisions remain human-led.
