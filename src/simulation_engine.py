"""Synthetic end-to-end HR interview simulation for Day 40.

This is a deterministic prototype harness. It simulates upstream component
scores and compares them with independent, manually assigned reference scores.
It does not call a live LLM, speech model, or production Zecpath service.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

CANDIDATE_TYPES = {"confident", "hesitant", "inexperienced", "overqualified"}
COMPONENTS = ("communication", "behavioral", "hr_interview", "logical_reasoning", "situational_judgement")

class InterviewSimulationEngine:
    def __init__(self, scenarios_path: str | Path, config_path: str | Path):
        self.scenarios = json.loads(Path(scenarios_path).read_text(encoding="utf-8"))
        self.config = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self._validate()

    def _validate(self):
        ids=set()
        for item in self.scenarios:
            if item.get("candidate_type") not in CANDIDATE_TYPES:
                raise ValueError(f"Unsupported candidate type: {item.get('candidate_type')}")
            if item.get("session_id") in ids:
                raise ValueError("Duplicate session_id")
            ids.add(item.get("session_id"))
            if not item.get("manual_reference"):
                raise ValueError("Manual reference scores are required")

    def run(self) -> list[dict[str, Any]]:
        results=[]
        weights=self.config["overall_weights"]
        for session in self.scenarios:
            ai_components=session["simulated_ai_scores"]
            manual=session["manual_reference"]
            ai_total=self._weighted(ai_components,weights)
            manual_total=self._weighted(manual,weights)
            component_deltas={k: round(ai_components[k]-manual[k],2) for k in weights}
            results.append({
                "session_id":session["session_id"],
                "candidate_id":session["candidate_id"],
                "candidate_type":session["candidate_type"],
                "role":session["role"],
                "ai_component_scores":ai_components,
                "manual_reference_scores":manual,
                "ai_overall_score":ai_total,
                "manual_overall_score":manual_total,
                "overall_delta":round(ai_total-manual_total,2),
                "component_deltas":component_deltas,
                "absolute_error":round(abs(ai_total-manual_total),2),
                "scoring_inconsistency":abs(ai_total-manual_total) >= self.config["inconsistency_threshold"],
                "session_notes":session.get("session_notes",[])
            })
        return results

    @staticmethod
    def _weighted(scores, weights):
        active={k:v for k,v in scores.items() if k in weights and v is not None}
        if not active: return None
        total=sum(weights[k] for k in active)
        if total<=0: raise ValueError("Active score weights must sum to a positive value")
        for key,value in active.items():
            if not isinstance(value,(int,float)) or not 0<=value<=100:
                raise ValueError(f"{key} must be between 0 and 100")
        return round(sum(active[k]*weights[k] for k in active)/total,2)
