# Day 33 – Question Bank Architecture

## 1. Question bank objectives
Maintain a reusable, versioned, role-aware question repository. Each question must be mapped to an HR category, role family, experience band, and evaluation rubric.

## 2. Question bank data flow

```mermaid
flowchart LR
    ADMIN[HR / Content Admin] --> REVIEW[Question Authoring & Review]
    REVIEW --> VALID[Schema & Policy Validation]
    VALID --> STORE[(Versioned Question Bank)]
    ROLE[Job Role Profile] --> FILTER[Question Retrieval & Filtering]
    EXP[Experience Band] --> FILTER
    CAT[Interview Category] --> FILTER
    STORE --> FILTER
    FILTER --> SELECT[Question Selection & De-duplication]
    SELECT --> SESSION[Interview Session]
    SESSION --> FEEDBACK[Question Performance Feedback]
    FEEDBACK --> REVIEW
```

## 3. Required question categories
1. Self-introduction
2. Career journey
3. Strengths & weaknesses
4. Teamwork & culture fit
5. Career goals
6. Availability & commitment

The engine may add role-based questions after the common HR categories. These are selected according to technical/non-technical role family and Fresher/Experienced band.

## 4. Question record structure

| Field | Type | Description |
|---|---|---|
| question_id | string | Stable unique identifier |
| category | enum | One of the six required HR categories or `ROLE_BASED` |
| role_family | enum | `ALL`, `TECHNICAL`, `NON_TECHNICAL` |
| experience_band | enum | `ALL`, `FRESHER`, `EXPERIENCED` |
| question_text | string | Candidate-facing primary question |
| intent | string | What the question is intended to assess |
| evaluation_dimensions | string[] | Job-relevant dimensions |
| rubric | object | Evidence anchors and scoring scale |
| follow_up_prompts | string[] | Optional neutral probes |
| difficulty | enum | `BASIC`, `INTERMEDIATE`, `ADVANCED` |
| language | string | Question language, e.g. `en` |
| version | integer | Content version |
| status | enum | `DRAFT`, `APPROVED`, `RETIRED` |

## 5. Role-based question generation rules
- Filter to `APPROVED` questions only.
- Match `role_family` and `experience_band`; `ALL` is a valid fallback.
- Select a balanced set across the required categories.
- Use the job profile only to select relevant role-based questions.
- Avoid repeating the same question in a session.
- Keep question difficulty appropriate to experience band.
- If no exact match exists, use an `ALL` fallback and record the fallback reason.

## 6. Follow-up eligibility
A follow-up may be asked when:
- The answer is too brief to evaluate against the question intent.
- A key part of the answer is ambiguous.
- A relevant example or outcome is missing.
- The candidate mentions an experience that needs clarification.

Do not ask a follow-up merely because the answer differs from an expected personal preference. Maximum follow-ups per primary question: 2. If still unclear, record `INSUFFICIENT_EVIDENCE`.

## 7. Evaluation rubric
Use a consistent 1–5 evidence scale:
- **1 – No relevant evidence:** response does not address the question.
- **2 – Limited evidence:** partial or unclear example; major details missing.
- **3 – Adequate evidence:** relevant answer with some supporting detail.
- **4 – Strong evidence:** clear, specific example and sound reasoning.
- **5 – Very strong evidence:** detailed, relevant example with clear actions, outcomes, and reflection.
- **NOT_ASSESSED:** capture failure, insufficient evidence, or question not asked.

Do not use this rubric to infer personality, culture similarity, protected traits, or general employability from unsupported signals.

## 8. Example question records
