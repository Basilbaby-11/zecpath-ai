# Sentiment Scoring Engine

A transparent English word-lexicon baseline counts configured positive and negative words.

`Polarity = (positive_count - negative_count) / (positive_count + negative_count) × 100`

Labels:
- POSITIVE: polarity above +10
- NEGATIVE: polarity below -10
- MIXED_OR_NEUTRAL: near-balanced evidence
- NEUTRAL: no configured sentiment terms found

The output includes evidence terms and counts. This measures language polarity only, not candidate emotion, stress, confidence, or personality. It can miss context, sarcasm, negation, and language variation; human review is required.
