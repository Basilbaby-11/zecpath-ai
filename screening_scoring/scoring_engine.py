"""Day 26: deterministic, explainable scoring of Day 25 screening answers.

This baseline intentionally avoids LLM-generated numeric scores. It uses Day 25
signals and optional recruiter-authored question rubrics. It is decision support,
not an automated hiring decision.
"""
from __future__ import annotations
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

DEFAULT_CONFIG = {
    "version": "1.0",
    "parameter_weights": {"clarity": 0.20, "relevance": 0.35, "completeness": 0.25, "consistency": 0.20},
    "minimum_answer_characters": 12,
    "filler_terms": ["um", "uh", "erm", "you know", "basically", "like"],
    "low_confidence_threshold": 0.70,
    "review_threshold": 70,
}

def _clamp(value: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("score must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError("score must be finite")
    return round(max(0.0, min(100.0, number)), 2)

def _normalise_weights(weights: Dict[str, float], available: Iterable[str]) -> Dict[str, float]:
    keys = list(available)
    total = sum(float(weights.get(k, 0)) for k in keys)
    if total <= 0:
        return {}
    return {k: float(weights.get(k, 0)) / total for k in keys}

class ScreeningScoringEngine:
    """Scores one or more Day 25 result records."""

    def __init__(self, config: Optional[Dict[str, Any]] = None, config_path: Optional[str] = None):
        loaded = {}
        if config_path:
            loaded = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self.config = {**DEFAULT_CONFIG, **loaded, **(config or {})}
        self.weights = self.config["parameter_weights"]
        if set(self.weights) != {"clarity", "relevance", "completeness", "consistency"}:
            raise ValueError("parameter_weights must define clarity, relevance, completeness and consistency")
        if any(float(v) < 0 for v in self.weights.values()) or sum(map(float, self.weights.values())) <= 0:
            raise ValueError("parameter weights must be non-negative and have a positive total")

    def _clarity(self, answer: str) -> Dict[str, Any]:
        if not answer.strip():
            return {"score": None, "evidence": "No answer text was supplied."}
        words = re.findall(r"\b[\w'-]+\b", answer.lower())
        if len(words) < 4:
            score = 55.0
            reason = "Very short answer; limited evidence is available to assess explanation clarity."
        else:
            score = 100.0
            if len(answer.strip()) < int(self.config["minimum_answer_characters"]):
                score -= 20
            filler_count = sum(len(re.findall(r"\b" + re.escape(term) + r"\b", answer.lower())) for term in self.config.get("filler_terms", []))
            score -= min(30, filler_count * 5)
            sentences = [s for s in re.split(r"[.!?]+", answer) if s.strip()]
            if not sentences:
                score -= 10
            elif len(words) > 12 and len(sentences) == 1:
                score -= 5
            reason = f"Assessed from answer length, sentence boundaries and {filler_count} configured filler-word occurrence(s); not an accent or fluency judgment."
        return {"score": _clamp(score), "evidence": reason}

    def _relevance(self, answer: str, understanding: Dict[str, Any], rubric: Dict[str, Any]) -> Dict[str, Any]:
        if not answer.strip():
            return {"score": None, "evidence": "No answer text was supplied."}
        if understanding.get("is_off_topic") is True:
            return {"score": 0.0, "evidence": "Day 25 marked the response as off-topic."}
        expected = set(understanding.get("metadata", {}).get("expected_intents") or [])
        detected = set(understanding.get("intents") or [])
        if not detected and understanding.get("intent"):
            detected.add(understanding["intent"])
        expected_match = bool(expected.intersection(detected)) if expected else None
        keywords = [str(x).lower() for x in rubric.get("expected_keywords", [])]
        answer_lower = answer.lower()
        keyword_hits = [k for k in keywords if k and k in answer_lower]
        if keywords:
            keyword_score = 100 * len(keyword_hits) / len(keywords)
            if expected_match is True:
                score = 0.65 * keyword_score + 35
            elif expected_match is False:
                score = 0.65 * keyword_score
            else:
                score = keyword_score
            evidence = f"Matched {len(keyword_hits)}/{len(keywords)} recruiter-configured expected keywords; Day 25 intent match: {expected_match}."
        elif expected_match is True:
            score, evidence = 85.0, "Detected Day 25 intent matches the question's expected intent."
        elif expected_match is False:
            score, evidence = 35.0, "Detected Day 25 intent does not match the question's expected intent."
        else:
            score, evidence = 60.0, "No expected intent or keyword rubric was available; provisional relevance score."
        return {"score": _clamp(score), "evidence": evidence}

    def _completeness(self, answer: str, understanding: Dict[str, Any], rubric: Dict[str, Any]) -> Dict[str, Any]:
        if not answer.strip():
            return {"score": None, "evidence": "No answer was supplied; missing answers are not treated as evidence of low competence."}
        missing = understanding.get("missing_fields") or []
        is_complete = understanding.get("is_complete")
        required = rubric.get("required_fields") or []
        if required:
            present = [field for field in required if field not in missing]
            score = 100 * len(present) / len(required)
            evidence = f"{len(present)}/{len(required)} recruiter-configured required fields appear present; Day 25 missing fields: {missing}."
        elif is_complete is True:
            score, evidence = 100.0, "Day 25 marked the answer complete with no missing fields."
        elif missing:
            score, evidence = 60.0, f"Day 25 identified missing fields: {missing}."
        else:
            score, evidence = 75.0, "Day 25 did not confirm completeness; provisional score."
        if understanding.get("is_vague") is True:
            score = min(score, 40.0)
            evidence += " Day 25 also marked the response as vague."
        return {"score": _clamp(score), "evidence": evidence}

    def _consistency(self, understanding: Dict[str, Any]) -> Dict[str, Any]:
        # A single answer cannot establish consistency across answers or sessions.
        return {"score": None, "evidence": "Not assessed: consistency requires comparison with other answers or verified records."}

    def score_question(self, record: Dict[str, Any], rubric: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        rubric = rubric or {}
        status = record.get("status", "success")
        if status != "success":
            return {"question_id": record.get("question_id") or record.get("audio_file"), "status": "unscorable", "score": None,
                    "parameter_scores": {}, "explanation": f"Source record status is {status}; no score generated."}
        understanding = record.get("understanding_result") or {}
        stt = record.get("stt_result") or {}
        metadata = understanding.get("metadata") or {}
        transcript_meta = metadata.get("transcript_metadata") or {}
        answer = str(stt.get("text") or transcript_meta.get("text") or record.get("answer") or "")
        question_id = transcript_meta.get("question_id") or record.get("question_id") or record.get("audio_file")
        eligible = metadata.get("turn_eligible_for_final_answer", True)
        if not eligible or transcript_meta.get("speaker") not in (None, "candidate"):
            return {"question_id": question_id, "question": record.get("question"), "status": "needs_review",
                    "score": None, "parameter_scores": {}, "explanation": "Turn is partial, interrupted, or not spoken by the candidate; excluded from scoring."}
        if not answer.strip():
            return {"question_id": question_id, "question": record.get("question"), "status": "unanswered",
                    "score": None, "parameter_scores": {}, "explanation": "No usable answer. It is excluded from the competence score and flagged for review."}
        params = {
            "clarity": self._clarity(answer),
            "relevance": self._relevance(answer, understanding, rubric),
            "completeness": self._completeness(answer, understanding, rubric),
            "consistency": self._consistency(understanding),
        }
        available = [k for k, v in params.items() if v["score"] is not None]
        effective_weights = _normalise_weights(self.weights, available)
        total = sum(params[k]["score"] * effective_weights[k] for k in available) if available else None
        confidence_values = [stt.get("confidence_score"), understanding.get("confidence")]
        confidence_values = [float(v) for v in confidence_values if isinstance(v, (int, float))]
        low_confidence = bool(confidence_values and min(confidence_values) < float(self.config["low_confidence_threshold"]))
        review_reasons = []
        if low_confidence: review_reasons.append("source confidence below configured threshold")
        if understanding.get("is_vague"): review_reasons.append("Day 25 marked answer vague")
        if understanding.get("is_complete") is False: review_reasons.append("Day 25 did not mark answer complete")
        if params["consistency"]["score"] is None: review_reasons.append("cross-answer consistency not assessed")
        return {
            "question_id": question_id, "question": record.get("question"), "status": "scored",
            "score": _clamp(total) if total is not None else None,
            "parameter_scores": {k: v["score"] for k, v in params.items()},
            "parameter_evidence": {k: v["evidence"] for k, v in params.items()},
            "effective_weights": {k: round(v, 4) for k, v in effective_weights.items()},
            "answer_character_count": len(answer), "detected_intents": understanding.get("intents", []),
            "missing_fields": understanding.get("missing_fields", []),
            "review_required": bool(review_reasons), "review_reasons": review_reasons,
            "explanation": "Weighted score uses only assessable dimensions; consistency is withheld until cross-answer evidence is available."
        }

    def score_screening(self, records: List[Dict[str, Any]], *, candidate_id: Optional[str] = None,
                        application_id: Optional[str] = None, rubrics: Optional[Dict[str, Dict[str, Any]]] = None) -> Dict[str, Any]:
        rubrics = rubrics or {}
        scored = []
        for record in records:
            understanding = record.get("understanding_result") or {}
            tm = (understanding.get("metadata") or {}).get("transcript_metadata") or {}
            qid = tm.get("question_id") or record.get("question_id") or record.get("audio_file") or ""
            scored.append(self.score_question(record, rubrics.get(qid)))
        valid = [x for x in scored if x.get("score") is not None]
        overall = round(sum(x["score"] for x in valid) / len(valid), 2) if valid else None
        unanswered = [x["question_id"] for x in scored if x["status"] == "unanswered"]
        review_required = any(x.get("review_required") or x["status"] in ("unanswered", "needs_review", "unscorable") for x in scored)
        if not scored or not valid:
            status = "INSUFFICIENT_DATA"
        elif review_required:
            status = "REVIEW_REQUIRED"
        else:
            status = "READY_FOR_RECRUITER_REVIEW"
        return {
            "candidate_id": candidate_id, "application_id": application_id,
            "screening_score": overall, "score_scale": "0-100",
            "status": status, "human_review_required": True,
            "question_count": len(scored), "scored_question_count": len(valid),
            "unanswered_questions": unanswered, "question_scores": scored,
            "scoring_version": self.config.get("version", "1.0"),
            "aggregation": "Arithmetic mean of scorable question scores; unanswered/unscorable questions are excluded, not assigned zero.",
            "limitations": [
                "This is a deterministic baseline, not a validated psychometric or hiring instrument.",
                "Consistency is not measurable from one isolated answer and is excluded until cross-answer comparison is implemented.",
                "Clarity heuristics do not assess accent, disability, personality or communication style.",
                "Scores must not be used as the sole basis for rejection or selection."
            ]
        }

def score_screening(records: List[Dict[str, Any]], **kwargs: Any) -> Dict[str, Any]:
    return ScreeningScoringEngine().score_screening(records, **kwargs)
