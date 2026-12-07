
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from enum import Enum
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

class Trigger(str, Enum):
    NONE="NONE"; CLARIFICATION="CLARIFICATION"; DEEPENING="DEEPENING"
    EXAMPLE_BASED="EXAMPLE_BASED"; SCENARIO_BASED="SCENARIO_BASED"

class Depth(str, Enum):
    EMPTY="EMPTY"; SIMPLE="SIMPLE"; MODERATE="MODERATE"; DETAILED="DETAILED"

class NextAction(str, Enum):
    ASK_FOLLOW_UP="ASK_FOLLOW_UP"; EVALUATE="EVALUATE"
    MARK_INSUFFICIENT_EVIDENCE="MARK_INSUFFICIENT_EVIDENCE"

TOKENS = re.compile(r"[a-z0-9']+")
VAGUE = ("i don't know", "not sure", "something like that", "and so on",
         "many things", "various things", "good at everything", "i am hardworking",
         "i work hard", "i am a team player")
GENERIC = {"good","great","best","hardworking","responsible","passionate","dedicated"}
ACTIONS = {"built","created","designed","developed","implemented","managed","organized",
           "analysed","analyzed","tested","fixed","improved","led","coordinated",
           "reduced","increased","delivered","resolved","learned","researched","automated"}
OUTCOMES = {"result","resulted","improved","reduced","increased","saved","completed",
            "delivered","achieved","launched","resolved"}
EXAMPLES = {"example","project","instance","situation","when","during"}
STOP = {"the","and","for","with","that","this","was","were","have","has","had","from",
        "into","about","your","you","are","but","because","then","them","they","their",
        "there","which","what","when","where","while","would","could","should","will",
        "can","our","out","not","all","also","very","just","like","some"}

def tokens(text):
    return TOKENS.findall((text or "").lower())

@dataclass
class AnswerAnalysis:
    word_count: int
    depth: Depth
    vague: bool
    has_example: bool
    has_action: bool
    has_outcome: bool
    missing_detail: bool
    reasons: List[str] = field(default_factory=list)
    def to_dict(self):
        d=asdict(self); d["depth"]=self.depth.value; return d

@dataclass
class FollowUpDecision:
    eligible: bool
    trigger: Trigger
    next_action: NextAction
    reason: str
    suggested_prompt: Optional[str]
    analysis: AnswerAnalysis
    follow_up_number: int
    state_version: int
    def to_dict(self):
        return {"eligible":self.eligible,"trigger":self.trigger.value,
                "next_action":self.next_action.value,"reason":self.reason,
                "suggested_prompt":self.suggested_prompt,
                "analysis":self.analysis.to_dict(),
                "follow_up_number":self.follow_up_number,"state_version":self.state_version}

@dataclass
class ConversationState:
    session_id: str
    question_id: str
    primary_question: str
    follow_up_count: int=0
    max_follow_ups: int=2
    asked_prompts: List[str]=field(default_factory=list)
    asked_trigger_types: List[str]=field(default_factory=list)
    response_history: List[str]=field(default_factory=list)
    status: str="WAITING_FOR_ANSWER"
    version: int=0
    last_decision: Optional[Dict[str,Any]]=None
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,data):
        if not isinstance(data, dict):
            raise TypeError("conversation state must be a dictionary")
        state = cls(**data)
        if state.follow_up_count < 0 or state.max_follow_ups < 0:
            raise ValueError("follow-up counters cannot be negative")
        if state.follow_up_count > state.max_follow_ups:
            raise ValueError("follow_up_count cannot exceed max_follow_ups")
        if state.version < 0:
            raise ValueError("state version cannot be negative")
        return state

class AnswerAnalyzer:
    def analyze(self, answer: str) -> AnswerAnalysis:
        if answer is None:
            answer = ""
        if not isinstance(answer, str):
            raise TypeError("answer must be a string or None")
        clean=answer.strip(); ts=tokens(clean); st=set(ts); n=len(ts)
        vague=(not clean) or any(p in clean.lower() for p in VAGUE)
        has_example=bool(re.search(
            r"\b(for example|for instance|in my project|during my project|one example is|one project i)\b",
            clean.lower()))
        has_action=bool(st & ACTIONS); has_outcome=bool(st & OUTCOMES) or bool(
            re.search(r"\\b(by \\d+%|within \\d+|from .+ to .+)\\b",clean.lower()))
        reasons=[]
        if n==0: depth=Depth.EMPTY; reasons.append("EMPTY_RESPONSE")
        elif n<8: depth=Depth.SIMPLE; reasons.append("VERY_SHORT_RESPONSE")
        elif n<25: depth=Depth.MODERATE
        else: depth=Depth.DETAILED
        if vague or (len(st & GENERIC)>=2 and not has_action):
            vague=True; reasons.append("VAGUE_OR_GENERIC_LANGUAGE")
        if not has_example: reasons.append("NO_CONCRETE_EXAMPLE")
        if not has_action: reasons.append("NO_ACTION_DETAIL")
        if not has_outcome: reasons.append("NO_OUTCOME_DETAIL")
        missing=n<8 or vague or (not has_example and n<30) or (not has_action and n<25)
        return AnswerAnalysis(n,depth,vague,has_example,has_action,has_outcome,missing,reasons)

class FollowUpEngine:
    def __init__(self,max_follow_ups=2,similarity_threshold=0.72):
        self.max_follow_ups=max_follow_ups
        self.similarity_threshold=similarity_threshold
        self.analyzer=AnswerAnalyzer()
    def new_state(self,session_id,question_id,primary_question):
        return ConversationState(session_id,question_id,primary_question,
                                 max_follow_ups=self.max_follow_ups)
    def evaluate(self,state:ConversationState,answer:str)->FollowUpDecision:
        if not isinstance(state, ConversationState):
            raise TypeError("state must be a ConversationState")
        a=self.analyzer.analyze(answer)
        normalized_answer = " ".join((answer or "").casefold().split())
        previous_answers = [" ".join(x.casefold().split()) for x in state.response_history]
        state.response_history.append(answer or "")
        state.version+=1
        if normalized_answer and normalized_answer in previous_answers:
            d=self._make(False,Trigger.NONE,NextAction.MARK_INSUFFICIENT_EVIDENCE,
                         "DUPLICATE_ANSWER_DETECTED",None,a,state)
            state.status="INSUFFICIENT_EVIDENCE"; state.last_decision=d.to_dict(); return d
        if state.follow_up_count>=state.max_follow_ups:
            d=self._make(False,Trigger.NONE,NextAction.MARK_INSUFFICIENT_EVIDENCE,
                         "MAX_FOLLOW_UPS_REACHED",None,a,state)
            state.status="INSUFFICIENT_EVIDENCE"; state.last_decision=d.to_dict(); return d
        trigger,reason=self._choose(a)
        if trigger==Trigger.NONE:
            d=self._make(False,trigger,NextAction.EVALUATE,reason,None,a,state)
            state.status="READY_FOR_EVALUATION"; state.last_decision=d.to_dict(); return d
        prompt=self._prompt(trigger)
        if trigger.value in state.asked_trigger_types:
            reason = "TRIGGER_ALREADY_USED"
        if self._repetitive(prompt,state.asked_prompts) or trigger.value in state.asked_trigger_types:
            alternatives=[t for t in (Trigger.CLARIFICATION,Trigger.DEEPENING,
                Trigger.EXAMPLE_BASED,Trigger.SCENARIO_BASED)
                if t!=trigger and t.value not in state.asked_trigger_types]
            replacement=next(((t,self._prompt(t)) for t in alternatives
                              if not self._repetitive(self._prompt(t),state.asked_prompts)),None)
            if replacement: trigger,prompt=replacement; reason="ALTERNATE_NON_REPETITIVE_PROBE"
            else:
                d=self._make(False,Trigger.NONE,NextAction.EVALUATE,
                             "REPETITION_GUARD_BLOCKED_FOLLOW_UP",None,a,state)
                state.status="READY_FOR_EVALUATION"; state.last_decision=d.to_dict(); return d
        d=self._make(True,trigger,NextAction.ASK_FOLLOW_UP,reason,prompt,a,state)
        state.status="FOLLOW_UP_PENDING"; state.last_decision=d.to_dict(); return d
    def record_follow_up(self,state,decision):
        if not decision.eligible or not decision.suggested_prompt:
            raise ValueError("Cannot record an ineligible follow-up.")
        if state.follow_up_count>=state.max_follow_ups: raise ValueError("Follow-up limit reached.")
        state.follow_up_count+=1; state.asked_prompts.append(decision.suggested_prompt)
        state.asked_trigger_types.append(decision.trigger.value)
        state.status="WAITING_FOR_FOLLOW_UP_ANSWER"; state.version+=1
    def _choose(self,a):
        if a.word_count==0: return Trigger.CLARIFICATION,"EMPTY_ANSWER_NEEDS_CLARIFICATION"
        if a.vague: return Trigger.CLARIFICATION,"VAGUE_OR_GENERIC_ANSWER"
        if a.depth==Depth.SIMPLE or a.missing_detail:
            if not a.has_example: return Trigger.EXAMPLE_BASED,"SHORT_ANSWER_NEEDS_EXAMPLE"
            return Trigger.DEEPENING,"SIMPLE_ANSWER_NEEDS_MORE_DETAIL"
        if a.depth==Depth.DETAILED and a.has_action:
            return Trigger.SCENARIO_BASED,"DETAILED_ANSWER_ELIGIBLE_FOR_SCENARIO_PROBE"
        if not a.has_example: return Trigger.EXAMPLE_BASED,"ANSWER_NEEDS_CONCRETE_EXAMPLE"
        if not a.has_outcome: return Trigger.DEEPENING,"ANSWER_NEEDS_OUTCOME_DETAIL"
        return Trigger.NONE,"SUFFICIENT_DETAIL_FOR_EVALUATION"
    def _prompt(self,t):
        return {
          Trigger.CLARIFICATION:"Could you clarify what you mean and describe the specific point you would like us to understand?",
          Trigger.EXAMPLE_BASED:"Could you share one specific example or project that demonstrates your answer?",
          Trigger.DEEPENING:"What steps did you personally take, and what was the result?",
          Trigger.SCENARIO_BASED:"Imagine a similar situation with a tighter deadline or an unexpected obstacle. How would you approach it, and why?"
        }[t]
    def _repetitive(self,candidate,previous):
        c={x for x in tokens(candidate) if x not in STOP}
        for old in previous:
            o={x for x in tokens(old) if x not in STOP}
            if c and o and len(c&o)/len(c|o)>=self.similarity_threshold: return True
        return False
    @staticmethod
    def _make(eligible,trigger,action,reason,prompt,a,state):
        return FollowUpDecision(eligible,trigger,action,reason,prompt,a,
                                state.follow_up_count+(1 if eligible else 0),state.version)

def evaluate_answer(answer,primary_question="Please describe your experience.",
                    session_id="demo-session",question_id="demo-question"):
    e=FollowUpEngine(); s=e.new_state(session_id,question_id,primary_question)
    return e.evaluate(s,answer).to_dict()
