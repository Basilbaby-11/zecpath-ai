"""Safe, deterministic routing for screening edge cases."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any, Optional

@dataclass(frozen=True)
class FailureDecision:
    action: str
    reason: str
    retry_count: int
    max_retries: int
    scoreable: bool
    preserve_previous_answers: bool = True
    automatic_rejection: bool = False
    def to_dict(self): return asdict(self)

class FailureManager:
    def __init__(self, max_retries: int = 2):
        if max_retries < 0: raise ValueError("max_retries must be >= 0")
        self.max_retries=max_retries
        self._counts: dict[str,int]={}

    def handle(self, *, question_id: str, failure_type: str, retryable: bool = True,
               previous_answers: Optional[list[dict[str,Any]]] = None) -> FailureDecision:
        if not question_id.strip(): raise ValueError("question_id is required")
        if failure_type in {"mixed_language", "language_conflict"}:
            return FailureDecision("human_review", failure_type, self._counts.get(question_id,0), self.max_retries, False)
        if failure_type in {"stt_service_failure", "provider_timeout", "audio_unavailable"}:
            return FailureDecision("mark_for_follow_up", failure_type, self._counts.get(question_id,0), self.max_retries, False)
        if not retryable:
            return FailureDecision("mark_for_follow_up", failure_type, self._counts.get(question_id,0), self.max_retries, False)
        count=self._counts.get(question_id,0)
        if count < self.max_retries:
            count += 1
            self._counts[question_id]=count
            return FailureDecision("retry", failure_type, count, self.max_retries, False)
        return FailureDecision("mark_for_follow_up", "retry_limit_exhausted:"+failure_type, count, self.max_retries, False)

    def reset_question(self, question_id: str) -> None:
        self._counts.pop(question_id, None)
