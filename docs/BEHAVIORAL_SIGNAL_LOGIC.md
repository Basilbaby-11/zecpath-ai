# Behavioral Signal Logic

## Processing flow
```mermaid
flowchart TD
 A[Candidate transcript] --> B[Text normalization]
 B --> C[Hesitation markers]
 B --> D[Sentiment polarity]
 E[Word timestamps] --> F[Long pause detection]
 G[Related candidate statements] --> H[Possible contradiction checks]
 C --> I[Signal aggregation]
 D --> I
 F --> I
 H --> I
 J[Answer evidence rubric] --> K[Response evidence score]
 I --> L[Recruiter review]
 K --> L
```

## Hesitation markers
- Long pauses: detected from word-level timestamps at or above the configured 2-second threshold.
- Repeated words: adjacent repeated tokens.
- Uncertainty phrases: “I think”, “maybe”, “perhaps”, “I am not sure”, “I guess”, and similar configured phrases.

These are observable patterns, not evidence of stress, low confidence, dishonesty, or ability.

## Behavioral confidence score
The system intentionally does not assign psychological confidence or stress scores. Instead, it can calculate a job-relevant **Response Evidence Score**:

`E = 25R + 25X + 25A + 25O`

Each variable is 1 if present, otherwise 0:
- R: response is relevant
- X: specific example provided
- A: candidate action described
- O: outcome described

Labels: STRONG_EVIDENCE (75–100), PARTIAL_EVIDENCE (50–74), LIMITED_EVIDENCE (0–49). This is not a confidence score.

## Contradiction flags
The baseline detects a narrow set of explicit can/cannot and do/do-not conflicts across supplied statements. Flags require neutral human clarification. Context and changed circumstances may explain apparent conflicts.

## Governance
Sentiment is lexicon polarity only. Do not infer emotion, stress, honesty, personality, or suitability. Do not score accent, dialect, pitch, or disability-related speech patterns. Recruiters retain final decisions.
