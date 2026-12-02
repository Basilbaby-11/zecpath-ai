# AI Interview Report Generator — Day 39

## Objective
Convert structured outputs from interview analysis into recruiter-ready insights and a readable natural-language report.

## Inputs
Candidate metadata; communication analysis; behavioral observations; Day 37 HR interview score; Day 38 logical reasoning and situational judgement scores; reviewer-entered strengths, development areas, job-related work indicators, risk flags and consistency checks.

## Processing
1. Validate candidate ID and score ranges.
2. Combine available HR and aptitude scores using configurable weights.
3. Renormalise weights when components are missing; report score coverage.
4. Organise strengths, development areas, work-related indicators and risk flags.
5. Highlight upstream consistency checks marked possible or confirmed inconsistency.
6. Generate structured JSON and a natural-language summary.
7. Render the structured report as Markdown for recruiter review.

## Cultural fit safeguard
Do not score vague “culture fit”, personality similarity, accent, background, age, gender, disability, religion, ethnicity or other protected/personal characteristics. This implementation uses only job-related work-style indicators (for example, evidence of documenting handovers or clarifying requirements). They are descriptive evidence, not a compatibility score.

## Limitations
The generator formats supplied analysis; it does not independently understand raw audio/transcripts, validate claims, diagnose honesty, infer personality, or recommend hire/reject. Human review and source-evidence verification are mandatory.
