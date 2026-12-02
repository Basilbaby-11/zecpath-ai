# Day 33 – HR Interview Flow Design Document

## 1. Objective
Specify the interview conversation phases, question/response lifecycle, state transitions, and follow-up rules for the foundational HR Interview Engine.

## 2. Conversation phases

| Phase | Purpose | Typical content | Exit condition |
|---|---|---|---|
| Introduction | Welcome the candidate and explain the process | Greeting, identity/session confirmation, consent and instructions | Candidate is ready |
| Core HR Questions | Cover the six required HR categories | Self-introduction, career journey, strengths/weaknesses, teamwork/culture, goals, availability | Required category set is complete or marked not assessed |
| Role-Based Evaluation | Ask questions relevant to role family and experience | Technical/non-technical role expectations; fresher/experienced question set | Configured role questions are complete |
| Closing | End politely and explain next steps | Candidate questions, thanks, process/communication expectations | Session is closed |

## 3. End-to-end flow

```mermaid
flowchart TD
    A[Create Interview Session] --> B[Load Candidate & Job Profile]
    B --> C[Resolve Role Family and Experience Band]
    C --> D[Introduction]
    D --> E[Select Next HR Category]
    E --> F[Generate / Retrieve Question]
    F --> G[Present One Question]
    G --> H[Capture Response]
    H --> I[Normalize Text / Transcript]
    I --> J[Analyze Answer Evidence]
    J --> K{Follow-up needed?}
    K -- Yes --> L{Follow-up count < 2?}
    L -- Yes --> M[Ask Neutral Follow-up]
    M --> H
    L -- No --> N[Mark Insufficient Evidence]
    K -- No --> O[Save Response & Evaluation]
    N --> O
    O --> P{More HR categories?}
    P -- Yes --> E
    P -- No --> Q[Role-Based Evaluation]
    Q --> R[Ask Role Questions & Capture Responses]
    R --> S[Closing]
    S --> T[Generate Interview Summary]
    T --> U[Complete Session & Notify Recruiter]
```

## 4. Question and response state structure

### Question state
`SELECTED` → `PRESENTED` → `ANSWER_RECEIVED` → (`FOLLOW_UP_PENDING` → `FOLLOW_UP_RECEIVED`)* → `EVALUATED` → `CLOSED`

### Response record
```json
{
  "response_id": "resp_0001",
  "session_id": "hris_0001",
  "question_id": "HR-SI-FR-001",
  "response_sequence": 1,
  "input_mode": "VOICE",
  "transcript": "I recently completed my degree...",
  "capture_status": "SUCCESS",
  "answer_status": "RECEIVED",
  "follow_up_eligible": false,
  "follow_up_reason": null,
  "evaluation_status": "PENDING"
}
```

## 5. Follow-up decision contract
Input:
- Question ID and intent
- Candidate transcript
- Evidence completeness indicators
- Follow-up count for the primary question

Output:
- `eligible`: boolean
- `reason`: `AMBIGUOUS`, `TOO_BRIEF`, `MISSING_EXAMPLE`, `MISSING_OUTCOME`, `NONE`
- `suggested_prompt`: neutral, question-specific prompt or null
- `next_action`: `ASK_FOLLOW_UP`, `EVALUATE`, or `MARK_INSUFFICIENT_EVIDENCE`

## 6. Interview state transition rules
- A session starts as `CREATED` and moves to `IN_PROGRESS` when the introduction begins.
- A pause preserves the current phase, question ID, response sequence, and follow-up count.
- A question cannot be evaluated before a response is received, except when explicitly marked `NOT_ASSESSED`.
- A primary question can have at most two follow-ups.
- A category is complete only when its required question is evaluated or explicitly marked `NOT_ASSESSED`.
- Closing is allowed after required categories and configured role-based questions are complete, or when the session is ended under an authorized exception.
- Every transition records timestamp, actor/service, previous state, new state, and reason.

## 7. Interview summary output
The summary should contain:
- Session and job identifiers
- Role family and experience band
- Categories covered and completion status
- Question IDs and response references
- Evidence-based category scores and rubric explanations
- `NOT_ASSESSED` items and capture limitations
- Follow-up questions asked
- Recruiter review notes and final recruiter decision (entered separately)

## 8. Non-functional requirements
- Reliability: session state must survive reconnects and service restarts.
- Traceability: every question selection and state transition must be auditable.
- Privacy: apply least-privilege access and configured retention for audio/transcripts.
- Fairness: use consistent question/rubric sets for comparable candidates; avoid protected-trait inference.
- Safety: provide a clear stop/exit path and do not pressure candidates to disclose sensitive personal information.
