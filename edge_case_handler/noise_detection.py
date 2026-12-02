"""Evaluate supplied audio-capture measurements; never infer noise from transcript text."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass(frozen=True)
class NoiseAssessment:
    status: str
    reasons: list[str]
    retry_recommended: bool
    def to_dict(self): return asdict(self)

def assess_noise(*, snr_db: Optional[float] = None, clipping_ratio: Optional[float] = None,
                 min_snr_db: float = 8.0, max_clipping_ratio: float = 0.02) -> NoiseAssessment:
    reasons=[]
    if snr_db is not None:
        if snr_db < -10 or snr_db > 100: reasons.append("invalid_snr_measurement")
        elif snr_db < min_snr_db: reasons.append("low_signal_to_noise_ratio")
    if clipping_ratio is not None:
        if not 0 <= clipping_ratio <= 1: reasons.append("invalid_clipping_measurement")
        elif clipping_ratio > max_clipping_ratio: reasons.append("excessive_clipping")
    if not reasons: return NoiseAssessment("not_measured" if snr_db is None and clipping_ratio is None else "acceptable", [], False)
    return NoiseAssessment("measurement_error" if any(x.startswith("invalid_") for x in reasons) else "poor_quality", reasons, True)
