"""Assess audio metadata and transcript quality; does not inspect raw audio."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass(frozen=True)
class AudioQualityResult:
    status: str
    reasons: list[str]
    retry_recommended: bool
    scoreable: bool

    def to_dict(self):
        return asdict(self)

def assess_audio_quality(*, transcript: Optional[str], duration_seconds: Optional[float] = None,
                         stt_confidence: Optional[float] = None, clipped: bool = False,
                         min_duration_seconds: float = 0.8, min_confidence: float = 0.45) -> AudioQualityResult:
    reasons=[]
    text=(transcript or "").strip()
    if not text: reasons.append("empty_transcript")
    if duration_seconds is not None and duration_seconds < min_duration_seconds: reasons.append("audio_too_short")
    if stt_confidence is not None and not 0 <= stt_confidence <= 1: reasons.append("invalid_stt_confidence")
    elif stt_confidence is not None and stt_confidence < min_confidence: reasons.append("low_stt_confidence")
    if clipped: reasons.append("clipped_audio")
    # Confidence is optional and is not calibrated by Faster-Whisper in the current adapter.
    hard_failure = "invalid_stt_confidence" in reasons
    retry = bool(reasons) and not hard_failure
    return AudioQualityResult("unusable" if hard_failure or not text or clipped else ("review" if reasons else "acceptable"),
                              reasons, retry, not reasons)
