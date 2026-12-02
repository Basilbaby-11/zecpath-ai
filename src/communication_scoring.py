
import re
from dataclasses import asdict, dataclass
from typing import Optional

WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
FILLERS = ["um","uh","erm","like","you know","basically","actually","sort of","kind of"]
COMMON = set("the a an and or but if then is are was were be been to of in on at for from with by as that this it i we you they my our your have has had do did can could would should will not so because about into after before there what when where why how also".split())
ACTIONS = set("built created designed developed implemented managed organized planned tested improved resolved delivered presented learned coordinated led reduced increased explained evaluated researched".split())
RESULTS = set("result resulted achieved improved increased reduced completed delivered successfully outcome impact".split())
TRANSITIONS = ["first","second","finally","because","therefore","however","also","then","next","for example","as a result","overall","in conclusion"]

def words(t): return [x.lower() for x in WORD.findall(t or "")]
def clamp(x): return round(max(0,min(100,x)),2)

@dataclass
class CommunicationScore:
    overall_score: float
    fluency_score: float
    grammar_score: float
    vocabulary_score: float
    clarity_score: float
    answer_structure_score: float
    filler_word_count: int
    filler_words_per_100: float
    word_count: int
    sentence_count: int
    normalization_applied: bool
    normalization_note: str
    evidence: dict
    limitations: list
    def to_dict(self): return asdict(self)

class CommunicationScoringModel:
    DEFAULT_WEIGHTS={"fluency":.20,"grammar":.20,"vocabulary":.15,"clarity":.25,"answer_structure":.20}
    def __init__(self, weights: Optional[dict]=None):
        self.weights=dict(weights or self.DEFAULT_WEIGHTS)
        if set(self.weights)!=set(self.DEFAULT_WEIGHTS) or any(v<0 for v in self.weights.values()) or sum(self.weights.values())<=0:
            raise ValueError("Invalid component weights")
        total=sum(self.weights.values())
        self.weights={k:v/total for k,v in self.weights.items()}

    def score(self, transcript: str, question: str=""):
        text=(transcript or "").strip()
        ws=words(text); n=len(ws)
        sentences=[s.strip() for s in re.split(r"[.!?]+",text) if s.strip()]
        sc=len(sentences)
        filler_counts={f:len(re.findall(r"\b"+re.escape(f)+r"\b",text,re.I)) for f in FILLERS}
        fc=sum(filler_counts.values()); fr=fc/n*100 if n else 0
        avg=n/max(sc,1)
        fluency=(65+(20 if 6<=avg<=24 else 8 if avg>0 else 0))-2*fr if n else 0
        # Conservative text-only grammar proxy: capitalization and repeated adjacent tokens.
        caps=sum(1 for s in sentences if s[:1].isupper())/max(sc,1)
        repeated=sum(1 for a,b in zip(ws,ws[1:]) if a==b)
        grammar=55+12*caps+10- min(20,repeated*5) if n else 0
        vocab=(35+(len(set(ws))/n*40)+(sum(1 for w in set(ws) if w not in COMMON and len(w)>=5)/max(len(set(ws)),1)*25)) if n else 0
        lower=text.lower()
        clarity=45+(15 if sc>=2 else 0)+(15 if any(t in lower for t in TRANSITIONS) else 0)+(10 if 5<=avg<=25 else 0)
        if question:
            qset={w for w in words(question) if w not in COMMON}
            clarity+=min(15,30*len(qset & set(ws))/len(qset)) if qset else 0
        else: clarity+=5
        structure=35
        if any(x in lower for x in ["first","to begin","my background","the situation"]): structure+=15
        if set(ws)&ACTIONS or "for example" in lower or "in my project" in lower: structure+=25
        if set(ws)&RESULTS or "as a result" in lower or "overall" in lower: structure+=25
        if n == 0:
            clarity = 0
            structure = 0
        parts={"fluency":clamp(fluency),"grammar":clamp(grammar),"vocabulary":clamp(vocab),"clarity":clamp(clarity),"answer_structure":clamp(structure)}
        overall=clamp(sum(parts[k]*self.weights[k] for k in self.weights))
        short=n<20
        limitations=[]
        if not n: limitations.append("No transcript available; result is not assessable.")
        elif short: limitations.append("Short transcript; interpret scores cautiously and gather more evidence.")
        limitations += ["Transcript-only: does not assess accent, dialect, pronunciation, vocal delivery, or actual speaking rate.",
                        "Grammar, clarity, and structure are heuristic proxies; validate against human-rated examples.",
                        "Use equivalent prompts and capture conditions; recruiter review is required."]
        return CommunicationScore(overall,parts["fluency"],parts["grammar"],parts["vocabulary"],parts["clarity"],parts["answer_structure"],
            fc,round(fr,2),n,sc,short,
            f"Short-answer caution: {n} words." if short else "Ratios/rates used; no bonus for longer answers.",
            {"component_weights":self.weights,"component_scores":parts,"filler_counts":filler_counts,
             "average_words_per_sentence":round(avg,2) if sc else 0,
             "unique_word_ratio":round(len(set(ws))/n,3) if n else 0,
             "transition_signals":[t for t in TRANSITIONS if t in lower],
             "action_signals":sorted(set(ws)&ACTIONS),"outcome_signals":sorted(set(ws)&RESULTS)},limitations)
