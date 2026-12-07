"""Day 41: explainable cross-round candidate scoring.

Scores are decision-support indices, not probabilities or automated hiring decisions.
Missing round scores are excluded and available weights are renormalized.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping
import json

ROUND_KEYS = ("ats_score", "screening_score", "hr_interview_score")
DEFAULT_CONFIG = {
    "version": "1.0.0",
    "default_weights": {"ats_score": 0.30, "screening_score": 0.30, "hr_interview_score": 0.40},
    "role_weights": {
        "junior ai engineer": {"ats_score": 0.35, "screening_score": 0.30, "hr_interview_score": 0.35},
        "ai engineer": {"ats_score": 0.35, "screening_score": 0.30, "hr_interview_score": 0.35},
        "python developer": {"ats_score": 0.40, "screening_score": 0.25, "hr_interview_score": 0.35}
    },
    "minimum_score_coverage": 0.60,
    "human_review_required": True
}

def _validate_score(value: Any, key: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(f"{key} must be a number between 0 and 100, or null.")
    try:
        score = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{key} must be a number between 0 and 100, or null.") from exc
    if not 0 <= score <= 100:
        raise ValueError(f"{key} must be between 0 and 100.")
    return round(score, 2)

def _validate_weights(weights: Mapping[str, Any]) -> dict[str, float]:
    if set(weights) != set(ROUND_KEYS):
        raise ValueError(f"Weights must define exactly: {', '.join(ROUND_KEYS)}")
    clean = {k: float(weights[k]) for k in ROUND_KEYS}
    if any(v < 0 for v in clean.values()) or sum(clean.values()) <= 0:
        raise ValueError("Weights must be non-negative and sum to a positive value.")
    total = sum(clean.values())
    return {k: v / total for k, v in clean.items()}

class UnifiedScoringEngine:
    def __init__(self, config: Mapping[str, Any] | None = None):
        self.config = deepcopy(DEFAULT_CONFIG)
        if config:
            self.config.update(dict(config))
        self.default_weights = _validate_weights(self.config["default_weights"])
        self.role_weights = {
            str(role).strip().lower(): _validate_weights(weights)
            for role, weights in self.config.get("role_weights", {}).items()
        }
        coverage = float(self.config.get("minimum_score_coverage", 0.60))
        if not 0 <= coverage <= 1:
            raise ValueError("minimum_score_coverage must be between 0 and 1.")
        self.minimum_score_coverage = coverage

    @classmethod
    def from_json(cls, path: str | Path) -> "UnifiedScoringEngine":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def calculate(self, candidate: Mapping[str, Any]) -> dict[str, Any]:
        candidate_id = str(candidate.get("candidate_id") or "").strip()
        if not candidate_id:
            raise ValueError("candidate_id is required.")
        role = str(candidate.get("role") or "unspecified").strip()
        role_key = role.lower()
        weights = self.role_weights.get(role_key, self.default_weights)
        scores = {key: _validate_score(candidate.get(key), key) for key in ROUND_KEYS}
        available = [key for key, value in scores.items() if value is not None]
        effective_weight_total = sum(weights[key] for key in available)
        coverage = round(effective_weight_total, 4)
        if available:
            normalized = {key: weights[key] / effective_weight_total for key in available}
            contributions = {key: round(scores[key] * normalized[key], 2) for key in available}
            overall = round(sum(contributions.values()), 2)
        else:
            normalized, contributions, overall = {}, {}, None

        missing = [key for key in ROUND_KEYS if scores[key] is None]
        flags = []
        if overall is None:
            status = "INSUFFICIENT_EVIDENCE"
            flags.append("No assessment round scores were supplied.")
        elif coverage < self.minimum_score_coverage:
            status = "INSUFFICIENT_EVIDENCE"
            flags.append("Available assessment weight is below the configured minimum coverage.")
        else:
            status = "READY_FOR_RECRUITER_REVIEW"
        if missing:
            flags.append("Missing assessment rounds: " + ", ".join(missing))
        return {
            "schema_version": "1.0.0",
            "candidate_id": candidate_id,
            "candidate_name": candidate.get("candidate_name"),
            "role": role,
            "score_type": "hiring_fit_index",
            "hiring_fit_percentage": overall,
            "unified_score": overall,
            "score_scale": "0-100",
            "interpretation": "Decision-support index; not a probability of being hired.",
            "round_scores": scores,
            "configured_weights": {k: round(v, 4) for k, v in weights.items()},
            "effective_weights": {k: round(v, 4) for k, v in normalized.items()},
            "weighted_contributions": contributions,
            "score_coverage": coverage,
            "score_coverage_percent": round(coverage * 100, 2),
            "missing_rounds": missing,
            "scoring_status": status,
            "human_review_required": True,
            "review_flags": flags,
            "generated_at": datetime.now(timezone.utc).isoformat()
        }

def load_unified_config(path: str | Path | None = None) -> dict[str, Any]:
    if path is None:
        return deepcopy(DEFAULT_CONFIG)
    return json.loads(Path(path).read_text(encoding="utf-8"))
