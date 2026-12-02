"""Compose Day 31 checks into one conservative pre-scoring decision."""
from __future__ import annotations
from typing import Any, Optional
from .audio_quality import assess_audio_quality
from .language_mixing import assess_language_mixing
from .missing_answers import assess_missing_answer
from .noise_detection import assess_noise
from .failure_manager import FailureManager

class EdgeCasePipeline:
    def __init__(self, max_retries: int = 2):
        self.failures=FailureManager(max_retries=max_retries)

    def evaluate(self, *, question_id: str, transcript: Optional[str], duration_seconds: Optional[float] = None,
                 stt_confidence: Optional[float] = None, clipped: bool = False,
                 snr_db: Optional[float] = None, clipping_ratio: Optional[float] = None,
                 declared_language: Optional[str] = None, detected_language: Optional[str] = None,
                 explicit_decline: bool = False, stt_failed: bool = False) -> dict[str,Any]:
        if stt_failed:
            decision=self.failures.handle(question_id=question_id,failure_type="stt_service_failure",retryable=False)
            return {"action":decision.action,"scoreable":False,"reason":decision.reason,
                    "automatic_rejection":False,"preserve_previous_answers":True}
        audio=assess_audio_quality(transcript=transcript,duration_seconds=duration_seconds,
                                   stt_confidence=stt_confidence,clipped=clipped)
        lang=assess_language_mixing(transcript or "",declared_language=declared_language,detected_language=detected_language)
        missing=assess_missing_answer(transcript,min_words=2,explicit_decline=explicit_decline)
        noise=assess_noise(snr_db=snr_db,clipping_ratio=clipping_ratio)
        if lang.human_review_required:
            return {"action":"human_review","scoreable":False,"reason":";".join(lang.reasons),
                    "audio":audio.to_dict(),"language":lang.to_dict(),"missing":missing.to_dict(),"noise":noise.to_dict(),"automatic_rejection":False}
        failure_reason=None
        if not missing.scoreable: failure_reason=missing.reason
        elif not audio.scoreable: failure_reason=";".join(audio.reasons) or "audio_not_scoreable"
        elif noise.retry_recommended: failure_reason=";".join(noise.reasons)
        if failure_reason:
            decision=self.failures.handle(question_id=question_id,failure_type=failure_reason,retryable=True)
            action=decision.action
            return {"action":action,"scoreable":False,"reason":decision.reason,"retry_count":decision.retry_count,
                    "audio":audio.to_dict(),"language":lang.to_dict(),"missing":missing.to_dict(),"noise":noise.to_dict(),"automatic_rejection":False}
        return {"action":"accept_for_screening_review","scoreable":True,"reason":"quality_checks_passed",
                "audio":audio.to_dict(),"language":lang.to_dict(),"missing":missing.to_dict(),"noise":noise.to_dict(),"automatic_rejection":False}
