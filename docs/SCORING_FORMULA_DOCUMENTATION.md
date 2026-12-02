# Scoring Formula Documentation

## Weighted score
Each component is normalized to 0–100.

\[
S = 0.20F + 0.20G + 0.15V + 0.25C + 0.20A
\]

- F: Fluency / sentence continuity proxy (20%)
- G: Grammar quality proxy (20%)
- V: Vocabulary range (15%)
- C: Clarity of explanation (25%)
- A: Answer structure (20%)

The final score is clamped to 0–100.

## Feature calculation
- Fluency uses sentence count, average sentence length, and filler occurrences per 100 words. A 2-point penalty is applied per filler per 100 words.
- Grammar uses sentence capitalization/segmentation and repeated adjacent words. This is a limited proxy, not a full grammar checker.
- Vocabulary uses unique-word ratio and the ratio of distinct non-common words of at least five characters.
- Clarity uses sentence segmentation, transition terms, average sentence length, and optional overlap with question terms.
- Answer structure looks for opening/context, action/example, and outcome/conclusion signals.

## Normalization and bias controls
- Use ratios and rates to reduce raw length effects.
- Do not award extra credit merely for longer answers.
- Answers under 20 words are flagged for cautious interpretation, not automatically penalized solely for brevity.
- Use comparable questions, languages, time limits, and transcript conditions.
- Do not score accent, dialect, pronunciation, voice pitch, gender, age, or demographic proxies.
- Empty transcript is not assessable and should not be interpreted as a zero candidate rating.
- Human recruiter review is required.

## Limitations
This is a deterministic transcript-based baseline, not a validated language proficiency or psychometric instrument. Grammar, clarity, and structure are heuristics. Validate against human-rated samples before production.
