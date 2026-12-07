
"""Zecpath Day 37 – Explainable HR interview scoring engine.

Scores job-related answer evidence. The confidence dimension is deliberately
operationalized as answer-evidence confidence (specificity/action/outcome),
not psychological confidence, stress, personality, or vocal style.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence
import json
import math

DEFAULT_WEIGHTS={
    "answer_relevance":0.35,
    "communication":0.25,
    "confidence_evidence":0.15,
    "consistency":0.25,
}
VALID_COMPONENTS=set(DEFAULT_WEIGHTS)

def _clamp(v):
    try:
        number = float(v)
    except (TypeError, ValueError) as exc:
        raise ValueError("score components must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError("score components must be finite numbers")
    return round(max(0.0,min(100.0,number)),2)

def _weighted(values,weights):
    available=[k for k,v in values.items() if v is not None and k in weights]
    if not available: return None
    denom=sum(weights[k] for k in available)
    if denom<=0: return None
    return _clamp(sum(float(values[k])*weights[k] for k in available)/denom)

@dataclass
class QuestionScore:
    question_id:str
    score:Optional[float]
    component_scores:Dict[str,Optional[float]]
    weighted_contributions:Dict[str,float]
    evidence:Dict[str,Any]
    missing_components:List[str]
    def to_dict(self): return asdict(self)

@dataclass
class CandidateHRReport:
    candidate_id:str
    interview_id:str
    overall_score:Optional[float]
    rating_label:str
    question_count:int
    answered_question_count:int
    coverage_percent:float
    component_averages:Dict[str,Optional[float]]
    question_scores:List[QuestionScore]
    scoring_weights:Dict[str,float]
    normalization_method:str
    interpretation_notes:List[str]
    def to_dict(self):
        d=asdict(self)
        d["question_scores"]=[q.to_dict() if isinstance(q,QuestionScore) else q for q in self.question_scores]
        return d
    def to_json(self,indent=2): return json.dumps(self.to_dict(),indent=indent)

class HRInterviewScoringEngine:
    def __init__(self,weights:Optional[Dict[str,float]]=None,min_answered_questions:int=1):
        raw=dict(weights or DEFAULT_WEIGHTS)
        if set(raw)!=VALID_COMPONENTS:
            raise ValueError(f"Weights must contain exactly: {sorted(VALID_COMPONENTS)}")
        try:
            numeric = {k: float(v) for k, v in raw.items()}
        except (TypeError, ValueError) as exc:
            raise ValueError("Weights must be numeric.") from exc
        if any(not math.isfinite(v) or v < 0 for v in numeric.values()) or sum(numeric.values())<=0:
            raise ValueError("Weights must be finite, non-negative and have a positive total.")
        total=sum(numeric.values())
        self.weights={k:numeric[k]/total for k in numeric}
        self.min_answered_questions=max(1,int(min_answered_questions))

    def score_question(self,question:Dict[str,Any])->QuestionScore:
        qid=str(question.get("question_id","UNKNOWN"))
        relevance=self._optional_score(question.get("answer_relevance"))
        communication=self._optional_score(question.get("communication_score"))
        consistency=self._optional_score(question.get("consistency_score"))
        confidence=self._confidence_evidence(question.get("confidence_evidence"))
        values={
            "answer_relevance":relevance,
            "communication":communication,
            "confidence_evidence":confidence,
            "consistency":consistency,
        }
        present={k:v for k,v in values.items() if v is not None}
        score=_weighted(present,self.weights)
        total=sum(self.weights[k] for k in present)
        contributions={k:round((v*self.weights[k]/total),2) for k,v in present.items()} if total else {}
        missing=[k for k,v in values.items() if v is None]
        evidence={
            "answer_relevance_note":question.get("answer_relevance_note"),
            "communication_source":question.get("communication_source","Day 35 communication scoring model"),
            "consistency_note":question.get("consistency_note"),
            "confidence_evidence":question.get("confidence_evidence"),
            "available_weight_percent":round(total*100,2),
        }
        return QuestionScore(qid,score,values,contributions,evidence,missing)

    @staticmethod
    def _optional_score(value):
        if value is None: return None
        return _clamp(value)

    @staticmethod
    def _confidence_evidence(evidence):
        if evidence is None: return None
        if isinstance(evidence,(int,float)): return _clamp(evidence)
        # Evidence rubric: relevant, specific example, personal action, outcome.
        keys=("relevant","specific_example","action_described","outcome_described")
        return round(sum(bool(evidence.get(k,False)) for k in keys)/len(keys)*100,2)

    def score_interview(self,candidate_id:str,interview_id:str,questions:Sequence[Dict[str,Any]])->CandidateHRReport:
        qs=[self.score_question(q) for q in questions]
        answered=[q for q in qs if q.score is not None]
        # Equal question weighting: each answered question contributes once,
        # so a long interview does not dominate merely due to more transcript words.
        overall=_clamp(sum(q.score for q in answered)/len(answered)) if len(answered)>=self.min_answered_questions else None
        comp_averages={}
        for key in DEFAULT_WEIGHTS:
            vals=[q.component_scores[key] for q in qs if q.component_scores[key] is not None]
            comp_averages[key]=_clamp(sum(vals)/len(vals)) if vals else None
        coverage=round(len(answered)/len(qs)*100,2) if qs else 0.0
        label=self._label(overall)
        notes=[
            "Each answered question contributes equally to the interview average; transcript length does not add points.",
            "Missing components are excluded and the remaining configured weights are proportionally renormalized for that question.",
            "Coverage reports the percentage of questions with at least one valid scoring component; low coverage requires caution.",
            "Confidence is an answer-evidence rubric (relevance, example, action, outcome), not psychological confidence or stress.",
            "Consistency is an evidence-alignment input supplied by the upstream review process; possible contradictions require human clarification.",
            "This score is decision support only. Recruiters must review the evidence and make final decisions."
        ]
        if overall is None: notes.append("Insufficient scored answers to calculate an overall score.")
        elif coverage<70: notes.append("Coverage is below 70%; interpret the overall score cautiously.")
        return CandidateHRReport(str(candidate_id),str(interview_id),overall,label,len(qs),len(answered),
            coverage,comp_averages,qs,self.weights,
            "Equal mean of per-question weighted scores; available components renormalized per question.",
            notes)

    @staticmethod
    def _label(score):
        if score is None: return "NOT_ASSESSABLE"
        if score>=85: return "STRONG_EVIDENCE"
        if score>=70: return "GOOD_EVIDENCE"
        if score>=55: return "DEVELOPING_EVIDENCE"
        return "LIMITED_EVIDENCE"

def score_candidate(candidate_id,interview_id,questions,weights=None):
    return HRInterviewScoringEngine(weights).score_interview(candidate_id,interview_id,questions).to_dict()
