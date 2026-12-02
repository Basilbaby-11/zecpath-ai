"""Day 27 – explainable communication signal analysis.

Measures observable transcript/audio-timing indicators only. It does not infer
personality, honesty, competence, emotional state, or hiring suitability.
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_CONFIG = {
    "version": "1.0",
    "filler_terms": ["um", "uh", "erm", "er", "you know", "basically", "like", "so yeah"],
    "uncertainty_phrases": ["i am not sure", "i'm not sure", "not sure", "i think", "maybe", "perhaps", "possibly", "i guess", "i don't know", "i am unsure", "i'm unsure", "uncertain"],
    "positive_terms": ["enjoy", "interested", "successfully", "improved", "achieved", "completed", "effective", "confident", "good", "strong", "learned", "solved"],
    "negative_terms": ["failed", "difficult", "problem", "issue", "struggled", "unable", "poor", "bad", "confusing", "mistake", "weak"],
    "pause_threshold_seconds": 1.5,
    "long_pause_threshold_seconds": 3.0,
    "pace_bands_wpm": {"slow_max": 100, "fast_min": 180},
}

def _words(text: str) -> List[str]:
    return re.findall(r"\b[\w'-]+\b", text.lower())

def _count_phrases(text: str, phrases: List[str]) -> Dict[str, int]:
    low = text.lower()
    return {p: len(re.findall(r"(?<!\w)" + re.escape(p.lower()) + r"(?!\w)", low)) for p in phrases
            if re.search(r"(?<!\w)" + re.escape(p.lower()) + r"(?!\w)", low)}

def _duration_from_segments(segments: List[Dict[str, Any]]) -> Optional[float]:
    valid = []
    for seg in segments or []:
        try:
            start, end = float(seg["start"]), float(seg["end"])
            if start >= 0 and end >= start: valid.append((start, end))
        except (KeyError, TypeError, ValueError):
            continue
    if not valid: return None
    return max(e for _, e in valid) - min(s for s, _ in valid)

def _experience_months(text: str) -> Optional[int]:
    m = re.search(r"\b(\d+(?:\.\d+)?)\s*(years?|yrs?|months?|mos?)\b", text.lower())
    if not m: return None
    value=float(m.group(1)); unit=m.group(2)
    return round(value * (12 if unit.startswith(("year","yr")) else 1))

def _skill_polarities(text: str) -> Dict[str, bool]:
    skills = ["python","java","javascript","sql","machine learning","deep learning","tensorflow","pytorch"]
    result={}
    low=text.lower()
    for skill in skills:
        if skill not in low: continue
        # Conservative negation window immediately before skill mention.
        pattern=r"(?:\b(?:don't|do not|cannot|can't|never|not know|no experience with)\b[\w\s'-]{0,24})" + re.escape(skill)
        negative=bool(re.search(pattern,low))
        result[skill]=not negative
    return result

class ConfidenceSignalAnalyzer:
    def __init__(self, config: Optional[Dict[str, Any]]=None, config_path: Optional[str]=None):
        loaded=json.loads(Path(config_path).read_text(encoding="utf-8")) if config_path else {}
        self.config={**DEFAULT_CONFIG,**loaded,**(config or {})}

    def analyze_answer(self, record: Dict[str, Any]) -> Dict[str, Any]:
        if record.get("status","success") != "success":
            return {"question_id":record.get("question_id") or record.get("audio_file"),"status":"unavailable",
                    "explanation":"Source processing failed; no behavioral signals calculated."}
        stt=record.get("stt_result") or {}
        understanding=record.get("understanding_result") or {}
        tm=(understanding.get("metadata") or {}).get("transcript_metadata") or {}
        text=str(stt.get("text") or tm.get("text") or record.get("answer") or "")
        qid=tm.get("question_id") or record.get("question_id") or record.get("audio_file")
        segments=stt.get("segments") or tm.get("segments") or []
        duration=_duration_from_segments(segments)
        words=_words(text)
        word_count=len(words)
        wpm=round(word_count/(duration/60),2) if duration and duration > 0 else None
        fillers=_count_phrases(text,self.config["filler_terms"])
        filler_count=sum(fillers.values())
        pauses=[]
        valid=[]
        for seg in segments:
            try:
                start,end=float(seg["start"]),float(seg["end"])
                if end>=start: valid.append((start,end))
            except (KeyError,TypeError,ValueError): pass
        valid.sort()
        for (_,prev_end),(next_start,_) in zip(valid,valid[1:]):
            gap=round(max(0,next_start-prev_end),2)
            if gap >= float(self.config["pause_threshold_seconds"]):
                pauses.append({"duration_seconds":gap,"long_pause":gap>=float(self.config["long_pause_threshold_seconds"])})
        uncertainty=_count_phrases(text,self.config["uncertainty_phrases"])
        uncertainty_count=sum(uncertainty.values())
        positive=_count_phrases(text,self.config["positive_terms"])
        negative=_count_phrases(text,self.config["negative_terms"])
        pos_count=sum(positive.values()); neg_count=sum(negative.values())
        sentiment="neutral"
        if pos_count>neg_count: sentiment="positive"
        elif neg_count>pos_count: sentiment="negative"
        # Contradiction candidates are generated at screening-level across separate answers.
        pace_band=None
        if wpm is not None:
            bands=self.config["pace_bands_wpm"]
            pace_band="slow" if wpm < bands["slow_max"] else ("fast" if wpm > bands["fast_min"] else "typical")
        partial=not (understanding.get("metadata") or {}).get("turn_eligible_for_final_answer",True)
        return {
            "question_id":qid,"status":"analyzed","word_count":word_count,
            "duration_seconds":round(duration,2) if duration is not None else None,
            "speaking_rate_wpm":wpm,"pace_band":pace_band,
            "hesitation":{"filler_count":filler_count,"fillers":fillers,"pause_count":len(pauses),
                          "long_pause_count":sum(1 for p in pauses if p["long_pause"]),"pauses":pauses},
            "uncertainty":{"count":uncertainty_count,"phrases":uncertainty},
            "sentiment":{"label":sentiment,"positive_term_count":pos_count,"negative_term_count":neg_count,
                         "positive_terms":positive,"negative_terms":negative},
            "signals_limited":partial,
            "explanation":"Observable transcript and segment-timing indicators only. Pauses and sentiment words are context-dependent and are not proof of confidence, emotion or competence."
        }

    def detect_contradictions(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        facts=[]
        for record in records:
            if record.get("status","success")!="success": continue
            stt=record.get("stt_result") or {}
            und=record.get("understanding_result") or {}
            tm=(und.get("metadata") or {}).get("transcript_metadata") or {}
            text=str(stt.get("text") or tm.get("text") or record.get("answer") or "")
            qid=tm.get("question_id") or record.get("question_id") or record.get("audio_file")
            for skill,positive in _skill_polarities(text).items():
                facts.append({"type":"skill_claim","key":skill,"value":positive,"question_id":qid,"evidence":text})
            months=_experience_months(text)
            if months is not None:
                facts.append({"type":"experience_duration_months","key":"total_experience","value":months,"question_id":qid,"evidence":text})
        flags=[]
        for i,left in enumerate(facts):
            for right in facts[i+1:]:
                if left["question_id"]==right["question_id"] or left["type"]!=right["type"] or left["key"]!=right["key"]: continue
                conflict=False; explanation=""
                if left["type"]=="skill_claim" and left["value"]!=right["value"]:
                    conflict=True; explanation=f"Potentially conflicting statements about {left['key']}."
                elif left["type"]=="experience_duration_months" and abs(left["value"]-right["value"])>=12:
                    conflict=True; explanation="Potentially different total-experience durations were stated; context may explain the difference."
                if conflict:
                    flags.append({"type":"potential_contradiction","topic":left["key"],
                                  "question_ids":[left["question_id"],right["question_id"]],
                                  "evidence":[left["evidence"],right["evidence"]],
                                  "explanation":explanation,"review_required":True})
        return flags

    def analyze_screening(self, records: List[Dict[str, Any]], candidate_id: Optional[str]=None,
                          screening_session_id: Optional[str]=None) -> Dict[str, Any]:
        answers=[self.analyze_answer(r) for r in records]
        contradictions=self.detect_contradictions(records)
        total_words=sum(a.get("word_count",0) for a in answers if a.get("status")=="analyzed")
        total_duration=sum(a.get("duration_seconds") or 0 for a in answers if a.get("status")=="analyzed")
        avg_wpm=round(total_words/(total_duration/60),2) if total_duration>0 else None
        total_fillers=sum(a.get("hesitation",{}).get("filler_count",0) for a in answers)
        total_pauses=sum(a.get("hesitation",{}).get("pause_count",0) for a in answers)
        labels=[a["sentiment"]["label"] for a in answers if a.get("status")=="analyzed"]
        sentiment_summary={label:labels.count(label) for label in ("positive","neutral","negative")}
        return {
            "candidate_id":candidate_id,"screening_session_id":screening_session_id,
            "analysis_version":self.config.get("version","1.0"),
            "communication_metrics":{"total_words":total_words,"total_speech_duration_seconds":round(total_duration,2),
                                     "average_speaking_rate_wpm":avg_wpm,"total_filler_count":total_fillers,
                                     "total_pause_count":total_pauses},
            "sentiment_summary":sentiment_summary,
            "question_analysis":answers,"potential_contradictions":contradictions,
            "behavioral_indicators":{
                "hesitation_observed":total_fillers>0 or total_pauses>0,
                "uncertainty_language_observed":any(a.get("uncertainty",{}).get("count",0)>0 for a in answers),
                "potential_contradiction_observed":bool(contradictions),
                "communication_strength_indicators":{
                    "clear_transcript_available":any(a.get("word_count",0)>0 for a in answers),
                    "response_length_measured":any(a.get("word_count",0)>0 for a in answers),
                    "speaking_pace_measured":avg_wpm is not None,
                    "sentiment_language_measured":bool(labels)
                }
            },
            "human_review_required":bool(contradictions) or any(a.get("signals_limited") for a in answers),
            "interpretation_note":"These are descriptive communication signals, not a measure of a candidate's confidence, honesty, personality, emotional state, competence or suitability. Do not rank or reject candidates using sentiment, pauses, accent or speaking pace."
        }

def analyze_screening(records: List[Dict[str, Any]], **kwargs: Any) -> Dict[str, Any]:
    return ConfidenceSignalAnalyzer().analyze_screening(records,**kwargs)
