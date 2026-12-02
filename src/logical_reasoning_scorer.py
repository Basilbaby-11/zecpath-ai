import json
from pathlib import Path
DEFAULT={"logical_correctness":.35,"reasoning_process":.30,"problem_solving_approach":.20,"explanation_clarity":.15}
class LogicalReasoningScorer:
    def __init__(self,config_path=None):
        cfg=json.loads(Path(config_path).read_text()) if config_path else {"weights":DEFAULT,"scale_max":5}
        w=cfg["weights"]
        if not w or any(v<0 for v in w.values()) or sum(w.values())<=0: raise ValueError("Invalid weights")
        total=sum(w.values()); self.weights={k:v/total for k,v in w.items()}; self.scale_max=int(cfg.get("scale_max",5))
    def score(self,ratings,question_id=None):
        valid={k:v for k,v in ratings.items() if k in self.weights and v is not None}
        if not valid: raise ValueError("At least one supported rating is required")
        for k,v in valid.items():
            if not isinstance(v,(int,float)) or not 0<=v<=self.scale_max: raise ValueError(f"{k} must be between 0 and {self.scale_max}")
        active=sum(self.weights[k] for k in valid)
        score=sum(v/self.scale_max*self.weights[k] for k,v in valid.items())/active*100
        return {"question_id":question_id,"score":round(score,2),"dimension_scores":valid,"weights_used":{k:round(self.weights[k]/active,4) for k in valid},"coverage":round(len(valid)/len(self.weights),2),"interpretation":self.interpret(score)}
    @staticmethod
    def interpret(s):
        return "STRONG_REASONING_EVIDENCE" if s>=85 else "GOOD_REASONING_EVIDENCE" if s>=70 else "DEVELOPING_REASONING_EVIDENCE" if s>=50 else "LIMITED_REASONING_EVIDENCE"
