"""Assess STT output quality without inventing ASR confidence."""
from typing import Any
from .noise_detection import assess_noise

def assess_audio_quality(stt_result: dict[str, Any], *,
                         audio_metrics: dict[str, Any] | None = None,
                         min_confidence: float = 0.45,
                         min_words: int = 2) -> dict[str, Any]:
    if not isinstance(stt_result, dict):
        raise TypeError("stt_result must be a dictionary")
    text = stt_result.get("text", "")
    if not isinstance(text, str):
        raise TypeError("STT text must be a string")
    confidence = stt_result.get("confidence_score")
    if confidence is not None and (not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1):
        raise ValueError("confidence_score must be between 0 and 1")
    segments = stt_result.get("segments") or []
    silence = bool(stt_result.get("silence_detected")) or not text.strip()
    flags = []
    if silence:
        flags.append("silence_or_no_transcript")
    if confidence is not None and confidence < min_confidence:
        flags.append("low_asr_confidence")
    if text.strip() and len(text.split()) < min_words:
        flags.append("very_short_transcript")
    if stt_result.get("partial") or stt_result.get("completion_status") == "partial":
        flags.append("partial_transcript")
    if stt_result.get("interrupted") or stt_result.get("completion_status") == "interrupted":
        flags.append("interrupted_transcript")
    noise = assess_noise(audio_metrics)
    flags.extend(noise["flags"])
    severe = silence or "low_asr_confidence" in flags or noise["requires_retry"]
    review = bool(flags)
    return {
        "quality": "unusable" if severe else ("needs_review" if review else "usable"),
        "flags": sorted(set(flags)),
        "confidence_score": confidence,
        "word_count": len(text.split()),
        "segment_count": len(segments),
        "noise": noise,
        "retry_recommended": severe or "partial_transcript" in flags or "interrupted_transcript" in flags,
        "safe_to_score": not severe and not any(x in flags for x in ("partial_transcript", "interrupted_transcript")),
    }
