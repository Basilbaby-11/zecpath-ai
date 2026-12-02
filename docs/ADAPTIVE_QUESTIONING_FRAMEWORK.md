# Day 34 – Adaptive Questioning Framework

## Purpose
Adapt the next HR interview prompt to the candidate's latest response.

## Observable response signals
The baseline module evaluates word count/depth, vague or generic wording, concrete example, action detail, outcome detail, and missing evidence. These are transparent text heuristics, not a psychological confidence detector.

## Follow-up triggers

| Trigger | Condition | Example |
|---|---|---|
| Clarification | Empty, vague, generic | Could you clarify what you mean and describe the specific point you would like us to understand? |
| Example-based | Short answer lacks a concrete example | Could you share one specific example or project that demonstrates your answer? |
| Deepening | Actions or outcome details are missing | What steps did you personally take, and what was the result? |
| Scenario-based | Detailed answer with action evidence | Imagine a similar situation with a tighter deadline or an unexpected obstacle. How would you approach it, and why? |

## Difficulty adaptation
- Simple answer: ask for an example or a deeper probe.
- Moderate answer: target the missing example, action, or outcome.
- Detailed answer with action evidence: use a scenario-based probe.
- Empty/vague answer: clarify, then reassess.

## Anti-repetition
Store prior follow-up prompts. Compare token sets using Jaccard similarity (default threshold 0.72). If too similar, try an unused trigger. If no distinct alternative is available, stop probing and proceed to evaluation.

## Conversation state
`ConversationState` tracks session/question IDs, follow-up count/limit, asked prompts, trigger types, response history, status, version, and last decision. Use `to_dict()` and `from_dict()` to persist/restore through the existing Zecpath session store.

## Integration
```python
from src.follow_up_engine import FollowUpEngine
engine = FollowUpEngine(max_follow_ups=2)
state = engine.new_state("session-123", "HR-TW-ALL-001",
                         "Tell me about a time you worked with a team.")
decision = engine.evaluate(state, candidate_transcript)
if decision.eligible:
    present_to_candidate(decision.suggested_prompt)
    engine.record_follow_up(state, decision)  # after presentation
else:
    continue_to_evaluation(decision)
persist_session_state(state.to_dict())
```

This package keeps state in a serializable Python object; it does not implement production database persistence.
