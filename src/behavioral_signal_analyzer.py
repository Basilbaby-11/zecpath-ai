
import re
from dataclasses import asdict, dataclass
from typing import Optional, Sequence, Any

WORD=re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
UNCERT=["i think","maybe","perhaps","i'm not sure","i am not sure","i guess","possibly","probably","i don't remember","i cannot recall"]
POS={"achieved","improved","successful","successfully","good","great","positive","effective","completed","enjoyed","resolved","helpful","clear","strong","delivered"}
NEG={"failed","difficult","problem","challenge","poor","negative","confused","unclear","mistake","issue","blocked","unable","worried","frustrated","unfortunately","delay","missed"}

def words(s): return [x.lower() for x in WORD.findall(s or "")]

@dataclass
class SentimentResult:
    label:str; positive_count:int; negative_count:int; neutral_count:int
    polarity_score:float; evidence_terms:dict; note:str
    def to_dict(self): return asdict(self)

class SentimentScoringEngine:
    def score(self,text):
        ws=words(text); p=sorted(set(ws)&POS); n=sorted(set(ws)&NEG)
        total=len(p)+len(n)
        polarity=round((len(p)-len(n))/total*100,2) if total else 0.0
        label="NEUTRAL" if not total else "POSITIVE" if polarity>10 else "NEGATIVE" if polarity < -10 else "MIXED_OR_NEUTRAL"
        return SentimentResult(label,len(p),len(n),max(0,len(ws)-total),polarity,
            {"positive":p,"negative":n},
            "Lexicon language polarity only; not a measure of emotion, stress, or personality.")

class ConfidenceAnalyzer:
    def __init__(self,long_pause_threshold_seconds=2.0):
        self.threshold=long_pause_threshold_seconds
    def analyze_hesitation(self,transcript,word_timestamps:Optional[Sequence[dict]]=None):
        low=(transcript or "").lower(); ws=words(transcript)
        uncertainty=[]
        for phrase in UNCERT:
            c=len(re.findall(r"(?<!\w)"+re.escape(phrase)+r"(?!\w)",low))
            if c: uncertainty.append({"phrase":phrase,"count":c})
        repeated=sorted({w for w in ws if w not in {"i","we","you","they","the","a","an","and","or","to","of","in","on","is","are","was","were","it"} and ws.count(w)>1})
        pauses=[]
        if word_timestamps:
            ordered=sorted(word_timestamps,key=lambda x:float(x.get("start",0)))
            for a,b in zip(ordered,ordered[1:]):
                try: gap=float(b["start"])-float(a["end"])
                except (KeyError,TypeError,ValueError): continue
                if gap>=self.threshold:
                    pauses.append({"after_word":a.get("word"),"before_word":b.get("word"),"gap_seconds":round(gap,2)})
        return {"repeated_adjacent_words":repeated,"repeated_word_count":len(repeated),
                "uncertainty_phrases":uncertainty,"uncertainty_phrase_count":sum(x["count"] for x in uncertainty),
                "long_pauses":pauses,"long_pause_count":len(pauses),
                "pause_threshold_seconds":self.threshold,
                "note":"Observable transcript/timing patterns only; not proof of stress, low confidence, dishonesty, or poor ability."}

class ContradictionAnalyzer:
    def analyze(self,statements):
        # Detect only explicit can/cannot and do/do-not polarity pairs.
        patterns=[(re.compile(r"\bi can(?:not|'t) ([a-z]+(?: [a-z]+){0,2})",re.I),"can"),
                  (re.compile(r"\bi do(?: not|n't) ([a-z]+(?: [a-z]+){0,2})",re.I),"do")]
        found=[]
        for idx,text in enumerate(statements or []):
            for pat,kind in patterns:
                for m in pat.finditer(text):
                    found.append((idx,kind,m.group(1).lower(),"NEGATIVE"))
            for pat,kind in [(re.compile(r"\bi can ([a-z]+(?: [a-z]+){0,2})",re.I),"can"),
                             (re.compile(r"\bi do ([a-z]+(?: [a-z]+){0,2})",re.I),"do")]:
                for m in pat.finditer(text):
                    found.append((idx,kind,m.group(1).lower(),"POSITIVE"))
        flags=[]
        for i,a in enumerate(found):
            for b in found[i+1:]:
                if a[0]!=b[0] and a[1:3]==b[1:3] and a[3]!=b[3]:
                    flags.append({"type":"POSSIBLE_POLARITY_CONFLICT","topic_phrase":a[2],
                      "statement_indices":[a[0],b[0]],"statements":[statements[a[0]],statements[b[0]]],
                      "review_note":"Clarify neutrally; context or changed circumstances may explain this."})
        return flags

@dataclass
class BehavioralSignalResult:
    hesitation_markers:dict
    sentiment:SentimentResult
    contradiction_flags:list
    response_evidence_score:Optional[float]
    response_evidence_label:str
    recruiter_review_required:bool
    limitations:list
    def to_dict(self):
        d=asdict(self); d["sentiment"]=self.sentiment.to_dict(); return d

class BehavioralSignalAnalyzer:
    def __init__(self,long_pause_threshold_seconds=2.0):
        self.hesitation=ConfidenceAnalyzer(long_pause_threshold_seconds)
        self.sentiment=SentimentScoringEngine()
        self.contradictions=ContradictionAnalyzer()
    def analyze(self,transcript,word_timestamps=None,related_statements=None,response_evidence=None):
        score=None; label="NOT_ASSESSED"
        if response_evidence is not None:
            keys=["relevant","specific_example","action_described","outcome_described"]
            score=round(sum(bool(response_evidence.get(k,False)) for k in keys)/4*100,2)
            label="STRONG_EVIDENCE" if score>=75 else "PARTIAL_EVIDENCE" if score>=50 else "LIMITED_EVIDENCE"
        return BehavioralSignalResult(
            self.hesitation.analyze_hesitation(transcript,word_timestamps),
            self.sentiment.score(transcript),self.contradictions.analyze(related_statements),
            score,label,True,[
              "No psychological confidence, stress, anxiety, honesty, or personality inference is made.",
              "Pauses and repetition may reflect thinking time, language processing, accessibility needs, or recording issues.",
              "Sentiment is a simple lexicon and may miss context, sarcasm, negation, and language variation.",
              "Contradiction flags are clarification prompts, not dishonesty findings.",
              "Do not use as an automated hiring decision or candidate ranking."
            ])
