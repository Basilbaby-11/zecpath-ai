"""Detect missing, partial and empty candidate answers."""
from typing import Any

def assess_answer_completeness(turn: dict[str, Any], *, min_words: int = 2) -> dict[str, Any]:
    if not isinstance(turn, dict):
        raise TypeError("turn must be a dictionary")
    text = turn.get("normalized_text") or turn.get("text") or ""
    if not isinstance(text, str):
        raise TypeError("answer text must be a string")
    status = turn.get("completion_status")
    words = len(text.split())
    if turn.get("silence_detected") or status == "silence" or not text.strip():
        result, reason = "missing", "no_candidate_speech"
    elif turn.get("interrupted") or status == "interrupted":
        result, reason = "incomplete", "candidate_or_call_interrupted"
    elif turn.get("partial") or status == "partial":
        result, reason = "incomplete", "partial_transcript"
    elif words < min_words:
        result, reason = "possibly_incomplete", "answer_too_short_to_assess"
    else:
        result, reason = "present", None
    return {"answer_status": result, "reason": reason, "word_count": words,
            "requires_follow_up": result != "present"}
