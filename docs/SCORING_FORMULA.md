# Day 37 – HR Interview Scoring Formula

## 1. Component weights
| Parameter | Weight |
|---|---:|
| Answer relevance | 35% |
| Communication score | 25% |
| Confidence evidence | 15% |
| Consistency | 25% |
| **Total** | **100%** |

## 2. Per-question formula
For each question, only available components are used. Their configured weights are renormalized to sum to 100%:

\[
Q = \frac{\sum_{i \in A} w_i s_i}{\sum_{i \in A} w_i}
\]

Where \(A\) is the set of available components, \(w_i\) is the configured weight, and \(s_i\) is the component score (0–100).

## 3. Confidence evidence rubric
The assignment requests a confidence score. To avoid inferring a candidate's internal emotional state, this implementation uses an explainable **answer-evidence score**:
- Relevant response: 25 points
- Specific example: 25 points
- Personal action described: 25 points
- Outcome described: 25 points

This measures completeness and specificity of answer evidence, not psychological confidence, stress, eye contact, voice, accent, or personality.

## 4. Interview-level aggregation
The interview score is the arithmetic mean of the available per-question scores:

\[
HR = \frac{1}{N}\sum_{j=1}^{N} Q_j
\]

Each answered question contributes equally. More words or a longer interview do not automatically increase the score. The report separately shows coverage: scored questions divided by total questions.

## 5. Missing data and normalization
- Missing component values are not silently treated as zero.
- Available component weights are proportionally renormalized for each question.
- Questions with no scoreable components are excluded from the overall mean and reduce coverage.
- If fewer than the configured minimum number of questions can be scored, the report is `NOT_ASSESSABLE`.
- Compare candidates only when interview questions and scoring conditions are sufficiently comparable.

## 6. Rating labels
- 85–100: STRONG_EVIDENCE
- 70–84.99: GOOD_EVIDENCE
- 55–69.99: DEVELOPING_EVIDENCE
- 0–54.99: LIMITED_EVIDENCE

Labels describe evidence in the interview record, not a hiring recommendation.

## 7. Consistency and human review
The consistency score is an upstream input from evidence review. A possible contradiction is not proof of dishonesty; ask the candidate a neutral clarification question. The final score is decision support only and requires recruiter review.
