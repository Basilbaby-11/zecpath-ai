# Day 33 – HR Interview AI Structure

## 1. Purpose
Define the foundational architecture for Zecpath's AI-powered HR interview system. The engine conducts a structured, role-aware HR conversation, captures candidate responses, determines whether follow-up questions are appropriate, and produces an evidence-based evaluation for recruiter review.

## 2. High-level architecture

```mermaid
flowchart TD
    C[Candidate] --> UI[Interview Interface / Voice Channel]
    UI --> API[Interview Session API]
    API --> ORCH[HR Interview Orchestrator]
    ORCH --> STATE[Interview State Manager]
    ORCH --> QG[Role-Based Question Generator]
    ORCH --> CAP[Response Capture & Normalization]
    CAP --> NLP[Answer Understanding]
    NLP --> FU[Follow-up Eligibility Engine]
    FU --> ORCH
    QG --> QB[(Question Bank)]
    QG --> CFG[(Role & Experience Configuration)]
    ORCH --> PHASE[Conversation Phase Controller]
    PHASE --> EVAL[HR Evaluation Engine]
    EVAL --> REPORT[Interview Summary & Evidence]
    STATE --> DB[(Session Database)]
    CAP --> OBJ[(Audio / Transcript Storage)]
    REPORT --> DB
    REPORT --> REC[Recruiter Review Dashboard]
    ORCH --> AUDIT[Audit & Event Log]
```

## 3. Component responsibilities

| Component | Responsibility | Input | Output |
|---|---|---|---|
| Interview Session API | Creates, resumes, and closes an interview session | Candidate, job, session request | Session ID and status |
| HR Interview Orchestrator | Coordinates question selection, response capture, and transitions | Session state and events | Next action |
| Interview State Manager | Persists phase, question, attempt, and completion state | Session events | Updated state |
| Role-Based Question Generator | Selects questions using role type and experience level | Role profile, experience band, category | Question payload |
| Question Bank | Stores approved questions, tags, rubrics, and follow-up prompts | Question records | Searchable question set |
| Response Capture & Normalization | Captures text/audio response and normalizes transcript | Audio or typed answer | Transcript and capture metadata |
| Answer Understanding | Extracts answer themes and evidence relevant to the question | Transcript and question context | Structured answer evidence |
| Follow-up Eligibility Engine | Decides whether a clarification/probe is warranted | Answer evidence, policy, follow-up count | Follow-up decision |
| HR Evaluation Engine | Scores answer evidence against a rubric | Questions, responses, rubric | Category-level evaluation |
| Audit & Event Log | Records transitions and decisions for traceability | System events | Append-only event records |

## 4. Role and experience routing
- **Experience band:** Fresher / Experienced.
- **Role family:** Technical / Non-technical.
- **Role profile:** Job title, required competencies, seniority, and optional department.
- The question generator first filters by role family and experience band, then selects questions by category and difficulty.
- Fresher questions should emphasize learning, projects, communication, motivation, and potential.
- Experienced questions should emphasize career progression, ownership, collaboration, outcomes, and role expectations.
- Technical/non-technical routing changes the role-based question set; the HR categories remain common.

## 5. Interview state model

```json
{
  "session_id": "hris_0001",
  "candidate_id": "candidate_001",
  "job_id": "job_ai_engineer_001",
  "role_family": "technical",
  "experience_band": "fresher",
  "phase": "INTRODUCTION",
  "category": "SELF_INTRODUCTION",
  "current_question_id": "HR-SI-FR-001",
  "question_index": 1,
  "response_status": "PENDING",
  "follow_up_count": 0,
  "completed_categories": [],
  "status": "IN_PROGRESS"
}
```

Allowed session statuses: `CREATED`, `IN_PROGRESS`, `PAUSED`, `COMPLETED`, `CANCELLED`, `FAILED`.

## 6. Design controls
- Ask one primary question at a time.
- Do not infer protected or sensitive characteristics.
- Do not score accent, disability-related speech patterns, or demographic proxies.
- Evaluate job-relevant evidence against a consistent rubric.
- Allow `NOT_ASSESSED` when the answer or capture quality is insufficient.
- Keep recruiter review as the final decision point; the engine provides decision support, not autonomous hiring decisions.
- Store transcript/audio references with access controls and retention policy.
