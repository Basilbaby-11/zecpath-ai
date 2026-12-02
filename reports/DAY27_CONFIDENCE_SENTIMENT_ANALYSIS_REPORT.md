# Day 27 – Confidence & Sentiment Signal Analysis

## Objective
Measure observable communication signals from Day 25 transcript and segment output and produce a structured behavioral-indicators report.

## Implementation
- Hesitation: configured filler-word counts and pauses between timestamped transcript segments.
- Response length: word count per answer.
- Speaking pace: words per minute using segment duration where available.
- Sentiment: baseline positive/negative/neutral lexical indicators with matched-term evidence.
- Uncertainty: configured uncertainty phrase counts.
- Contradictions: conservative cross-answer checks for opposing skill claims and materially different stated experience durations.
- Communication indicators: whether transcript, response length, pace and sentiment measurements are available.

## Input integration
The runner reads the Day 25 batch format:
- `stt_result.text`
- `stt_result.segments[].start` and `.end`
- `understanding_result.metadata.transcript_metadata`
- `understanding_result.metadata.turn_eligible_for_final_answer`

No new transcription or Day 25 intent extraction is performed.

## Output
`reports/DAY27_BEHAVIORAL_INDICATORS_REPORT.json` contains communication metrics, per-question analysis, sentiment summary, potential contradictions, evidence, and human-review flags.

## Run in PowerShell
```powershell
python run_day27_confidence_analysis.py --input "reports\DAY25_REAL_AUDIO_TEST_OUTPUT.json"
```

## Tests
```powershell
python -m pytest tests/test_day27_confidence_analysis.py tests/test_day26_screening_scoring.py tests/test_day25_intent_engine.py tests/test_day25_day24_end_to_end.py tests/test_day24_transcripts.py -v
```

## Important interpretation safeguards
- The name “confidence signals” refers to observable speech/transcript features only. The engine does not infer psychological confidence, honesty, personality, emotion or competence.
- Sentiment is a lexical baseline and can misread negation, sarcasm, technical context and multilingual speech.
- Pauses, filler words and pace vary with language, disability, neurodiversity, network quality and context. They must not be used as standalone hiring criteria.
- Contradiction detection only flags possible conflicts using limited patterns; different contexts or time periods may explain them.
- All contradiction flags require human review. Do not automatically reject or rank candidates based on these indicators.
- The initial implementation is English-centric and requires human-labelled evaluation before production.


## Real Day 25 sample validation
- Questions analyzed: 3
- Total words: 165
- Total speech duration: 77.2 seconds
- Average speaking rate: 128.24 words/minute
- Filler occurrences: 5
- Pause gaps above configured threshold: 0
- Sentiment labels: {'positive': 0, 'neutral': 3, 'negative': 0}
- Potential contradictions: 0

The three-record sample is a functional smoke test, not a representative validation dataset. Neutral sentiment and zero detected contradictions mean only that the configured lexical rules did not find those signals in these records.
