DEFAULT={"issue_identification":.20,"prioritisation":.20,"action_quality":.30,"communication_and_escalation":.15,"risk_awareness":.15}
class ScenarioEvaluator:
    def __init__(self,weights=None):
        w=weights or DEFAULT
        if not w or any(v<0 for v in w.values()) or sum(w.values())<=0: raise ValueError("Invalid scenario weights")
        total=sum(w.values()); self.weights={k:v/total for k,v in w.items()}
    def evaluate(self,ratings,scenario_id=None,scale_max=5):
        valid={k:v for k,v in ratings.items() if k in self.weights and v is not None}
        if not valid: raise ValueError("At least one supported scenario rating is required")
        if scale_max<1: raise ValueError("scale_max must be positive")
        for k,v in valid.items():
            if not isinstance(v,(int,float)) or not 0<=v<=scale_max: raise ValueError(f"{k} must be between 0 and {scale_max}")
        active=sum(self.weights[k] for k in valid)
        score=sum(v/scale_max*self.weights[k] for k,v in valid.items())/active*100
        band="STRONG_SITUATIONAL_EVIDENCE" if score>=85 else "GOOD_SITUATIONAL_EVIDENCE" if score>=70 else "DEVELOPING_SITUATIONAL_EVIDENCE" if score>=50 else "LIMITED_SITUATIONAL_EVIDENCE"
        return {"scenario_id":scenario_id,"score":round(score,2),"dimension_scores":valid,"coverage":round(len(valid)/len(self.weights),2),"interpretation":band}
