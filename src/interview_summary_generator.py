"""Generate recruiter-ready summaries from structured interview-analysis inputs.

This module formats supplied evidence. It does not infer traits from protected
characteristics, make hiring decisions, or independently validate upstream scores.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

REQUIRED_SECTIONS = ("communication", "behavioral_signals", "hr_interview", "aptitude")

class InterviewSummaryGenerator:
    def __init__(self, config_path: str | Path | None = None):
        self.config = {}
        if config_path:
            self.config = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self.weights = self.config.get("overall_weights", {
            "hr_interview_score": 0.50,
            "logical_reasoning_score": 0.25,
            "situational_judgement_score": 0.25
        })
        if not self.weights or any(v < 0 for v in self.weights.values()) or sum(self.weights.values()) <= 0:
            raise ValueError("Overall weights must be non-negative with a positive total")
        total = sum(self.weights.values())
        self.weights = {k: v / total for k, v in self.weights.items()}

    @staticmethod
    def _score(value: Any, field: str) -> float | None:
        if value is None:
            return None
        if not isinstance(value, (int, float)) or not 0 <= value <= 100:
            raise ValueError(f"{field} must be between 0 and 100")
        return float(value)

    def generate(self, analysis: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(analysis, dict):
            raise ValueError("analysis must be a dictionary")
        candidate = analysis.get("candidate", {})
        if not candidate.get("candidate_id"):
            raise ValueError("candidate.candidate_id is required")

        hr = analysis.get("hr_interview", {})
        aptitude = analysis.get("aptitude", {})
        comm = analysis.get("communication", {})
        behavioral = analysis.get("behavioral_signals", {})
        hr_score = self._score(hr.get("overall_score"), "hr_interview.overall_score")
        logical = self._score(aptitude.get("logical_reasoning_score"), "aptitude.logical_reasoning_score")
        sj = self._score(aptitude.get("situational_judgement_score"), "aptitude.situational_judgement_score")

        # Renormalise only across supplied components; missing data is not zero.
        score_values = {
            "hr_interview_score": hr_score,
            "logical_reasoning_score": logical,
            "situational_judgement_score": sj
        }
        active = {k: v for k, v in score_values.items() if v is not None and k in self.weights}
        total_weight = sum(self.weights[k] for k in active)
        overall = round(sum(v * self.weights[k] for k, v in active.items()) / total_weight, 2) if active else None

        strengths = self._clean_list(analysis.get("strengths", []))
        weaknesses = self._clean_list(analysis.get("development_areas", []))
        risk_flags = self._clean_list(analysis.get("risk_flags", []))
        work_indicators = self._clean_list(analysis.get("job_related_work_indicators", []))
        inconsistencies = self._find_inconsistencies(analysis.get("consistency_checks", []))
        if inconsistencies:
            risk_flags.extend([f"Review inconsistency: {item['description']}" for item in inconsistencies])

        report = {
            "report_version": "1.0",
            "candidate": {
                "candidate_id": candidate["candidate_id"],
                "candidate_name": candidate.get("candidate_name", "Not provided"),
                "role": candidate.get("role", "Not provided"),
                "interview_date": candidate.get("interview_date", "Not provided")
            },
            "overall_hr_performance": {
                "score": overall,
                "score_coverage": round(len(active) / len(self.weights), 2) if self.weights else 0,
                "component_scores": score_values,
                "interpretation": self._band(overall) if overall is not None else "INSUFFICIENT_DATA"
            },
            "candidate_strengths": strengths,
            "development_areas": weaknesses,
            "job_related_work_style_indicators": work_indicators,
            "risk_flags": risk_flags,
            "inconsistencies": inconsistencies,
            "communication_summary": self._section_summary(comm),
            "behavioral_signal_summary": self._section_summary(behavioral),
            "hr_interview_summary": self._section_summary(hr),
            "aptitude_summary": self._section_summary(aptitude),
            "evidence_and_limitations": self._clean_list(analysis.get("evidence_and_limitations", [])),
            "human_review_required": True
        }
        report["natural_language_summary"] = self._write_narrative(report)
        return report

    @staticmethod
    def _clean_list(value):
        if value is None: return []
        if not isinstance(value, list): raise ValueError("Summary evidence fields must be lists")
        return [str(x).strip() for x in value if str(x).strip()]

    @staticmethod
    def _section_summary(section):
        if not isinstance(section, dict): return {}
        # Keep concise, explicitly supplied section details only.
        allowed = ("overall_score", "score", "interpretation", "summary", "notable_observations", "coverage")
        return {k: section[k] for k in allowed if k in section}

    @staticmethod
    def _find_inconsistencies(checks):
        results = []
        if checks is None: return results
        if not isinstance(checks, list): raise ValueError("consistency_checks must be a list")
        for item in checks:
            if not isinstance(item, dict): continue
            if item.get("status") in ("possible_inconsistency", "confirmed_inconsistency"):
                results.append({
                    "status": item["status"],
                    "description": str(item.get("description", "Unspecified inconsistency")),
                    "evidence": str(item.get("evidence", "Not provided"))
                })
        return results

    @staticmethod
    def _band(score):
        if score >= 85: return "STRONG_EVIDENCE"
        if score >= 70: return "GOOD_EVIDENCE"
        if score >= 50: return "DEVELOPING_EVIDENCE"
        return "LIMITED_EVIDENCE"

    @staticmethod
    def _write_narrative(report):
        c = report["candidate"]
        perf = report["overall_hr_performance"]
        score_text = f"{perf['score']}/100 ({perf['interpretation']})" if perf["score"] is not None else "not available"
        parts = [
            f"Interview summary for {c['candidate_name']} ({c['candidate_id']}) for the {c['role']} role.",
            f"The combined evidence score is {score_text}.",
        ]
        if report["candidate_strengths"]:
            parts.append("Observed strengths: " + "; ".join(report["candidate_strengths"]) + ".")
        if report["development_areas"]:
            parts.append("Development areas: " + "; ".join(report["development_areas"]) + ".")
        if report["job_related_work_style_indicators"]:
            parts.append("Job-related work indicators: " + "; ".join(report["job_related_work_style_indicators"]) + ".")
        if report["inconsistencies"]:
            parts.append(f"{len(report['inconsistencies'])} consistency item(s) require human review.")
        if report["risk_flags"]:
            parts.append("Items for reviewer attention: " + "; ".join(report["risk_flags"]) + ".")
        parts.append("This report organises supplied assessment evidence and is not an automated hiring recommendation. A recruiter must review the source evidence and context.")
        return " ".join(parts)
