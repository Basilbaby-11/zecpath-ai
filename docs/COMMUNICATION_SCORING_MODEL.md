# Communication Scoring Model

```mermaid
flowchart TD
 A[Candidate transcript] --> B[Text normalization]
 B --> C[Sentence and word segmentation]
 C --> D[Filler-word detection]
 C --> E[Fluency features]
 C --> F[Grammar proxy]
 C --> G[Vocabulary range]
 C --> H[Clarity features]
 C --> I[Answer structure]
 D --> J[Weighted score]
 E --> J
 F --> J
 G --> J
 H --> J
 I --> J
 J --> K[Normalization and limitations]
 K --> L[Score + evidence output]
 L --> M[Recruiter review]
```

| Dimension | Weight | Signals |
|---|---:|---|
| Fluency | 20% | Sentence continuity, sentence length, filler rate |
| Grammar quality | 20% | Basic sentence formatting and repeated words |
| Vocabulary range | 15% | Unique-word and lexical variety ratios |
| Clarity | 25% | Sentence segmentation, transitions, question-term overlap |
| Answer structure | 20% | Context, action/example, outcome signals |

The filler detector initially recognizes `um`, `uh`, `erm`, `like`, `you know`, `basically`, `actually`, `sort of`, and `kind of`. Context matters: a detected word may be meaningful rather than a filler.

This baseline only evaluates transcripts. It does not evaluate accent, dialect, pronunciation, vocal delivery, or actual speaking rate. It must be validated before hiring use.
