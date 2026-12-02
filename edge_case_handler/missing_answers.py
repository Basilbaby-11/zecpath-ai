"""Classify absent, partial and very short candidate answers."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass(frozen=True)
class MissingAnswerResult:
    status: str
    reason: str
    retry_recommended: bool
    scoreable: bool
    def to_dict(self): return asdict(self)

def assess_missing_answer(answer: Optional[str], *, min_words: int = 2, explicit_decline: bool = False) -> MissingAnswerResult:
    text=(answer or "").strip()
    if explicit_decline:
        return MissingAnswerResult("declined", "candidate_declined_to_answer", False, False)
    if not text:
        return MissingAnswerResult("missing", "no_answer_received", True, False)
    if len(text.split()) < min_words:
        return MissingAnswerResult("partial", "answer_too_short_for_reliable_assessment", True, False)
    return MissingAnswerResult("present", "answer_received", False, True)
