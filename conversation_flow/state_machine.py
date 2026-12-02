"""Small deterministic conversation state machine for AI screening calls."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional

class ConversationState(str, Enum):
    IDLE="IDLE"
    GREETING="GREETING"
    ASKING="ASKING"
    WAITING_FOR_RESPONSE="WAITING_FOR_RESPONSE"
    PROCESSING_RESPONSE="PROCESSING_RESPONSE"
    CLARIFYING="CLARIFYING"
    RETRYING="RETRYING"
    COMPLETED="COMPLETED"
    FAILED="FAILED"
    HUMAN_HANDOFF="HUMAN_HANDOFF"

class ConversationEvent(str, Enum):
    START_CALL="START_CALL"
    GREETING_COMPLETED="GREETING_COMPLETED"
    QUESTION_ASKED="QUESTION_ASKED"
    RESPONSE_RECEIVED="RESPONSE_RECEIVED"
    SILENCE_DETECTED="SILENCE_DETECTED"
    CONFUSION_DETECTED="CONFUSION_DETECTED"
    REPEATED_ANSWER_DETECTED="REPEATED_ANSWER_DETECTED"
    ANSWER_ACCEPTED="ANSWER_ACCEPTED"
    RETRY_REQUESTED="RETRY_REQUESTED"
    RETRY_LIMIT_REACHED="RETRY_LIMIT_REACHED"
    NEXT_QUESTION="NEXT_QUESTION"
    SCREENING_COMPLETED="SCREENING_COMPLETED"
    CALL_ERROR="CALL_ERROR"
    HUMAN_HELP_REQUESTED="HUMAN_HELP_REQUESTED"
    CANDIDATE_DISCONNECTED="CANDIDATE_DISCONNECTED"

_ALLOWED={
    ConversationState.IDLE:{ConversationEvent.START_CALL},
    ConversationState.GREETING:{ConversationEvent.GREETING_COMPLETED,ConversationEvent.CALL_ERROR,ConversationEvent.CANDIDATE_DISCONNECTED},
    ConversationState.ASKING:{ConversationEvent.QUESTION_ASKED,ConversationEvent.SCREENING_COMPLETED,ConversationEvent.CALL_ERROR,ConversationEvent.HUMAN_HELP_REQUESTED,ConversationEvent.CANDIDATE_DISCONNECTED},
    ConversationState.WAITING_FOR_RESPONSE:{ConversationEvent.RESPONSE_RECEIVED,ConversationEvent.SILENCE_DETECTED,ConversationEvent.CONFUSION_DETECTED,ConversationEvent.REPEATED_ANSWER_DETECTED,ConversationEvent.CALL_ERROR,ConversationEvent.HUMAN_HELP_REQUESTED,ConversationEvent.CANDIDATE_DISCONNECTED},
    ConversationState.PROCESSING_RESPONSE:{ConversationEvent.ANSWER_ACCEPTED,ConversationEvent.CONFUSION_DETECTED,ConversationEvent.REPEATED_ANSWER_DETECTED,ConversationEvent.SILENCE_DETECTED,ConversationEvent.NEXT_QUESTION,ConversationEvent.CALL_ERROR},
    ConversationState.CLARIFYING:{ConversationEvent.RETRY_REQUESTED,ConversationEvent.ANSWER_ACCEPTED,ConversationEvent.RETRY_LIMIT_REACHED,ConversationEvent.CALL_ERROR,ConversationEvent.HUMAN_HELP_REQUESTED,ConversationEvent.CANDIDATE_DISCONNECTED},
    ConversationState.RETRYING:{ConversationEvent.QUESTION_ASKED,ConversationEvent.RESPONSE_RECEIVED,ConversationEvent.SILENCE_DETECTED,ConversationEvent.CONFUSION_DETECTED,ConversationEvent.REPEATED_ANSWER_DETECTED,ConversationEvent.RETRY_LIMIT_REACHED,ConversationEvent.CALL_ERROR,ConversationEvent.CANDIDATE_DISCONNECTED},
    ConversationState.COMPLETED:set(),ConversationState.FAILED:set(),ConversationState.HUMAN_HANDOFF:set()
}
_TRANSITIONS={
 (ConversationState.IDLE,ConversationEvent.START_CALL):ConversationState.GREETING,
 (ConversationState.GREETING,ConversationEvent.GREETING_COMPLETED):ConversationState.ASKING,
 (ConversationState.ASKING,ConversationEvent.QUESTION_ASKED):ConversationState.WAITING_FOR_RESPONSE,
 (ConversationState.ASKING,ConversationEvent.SCREENING_COMPLETED):ConversationState.COMPLETED,
 (ConversationState.WAITING_FOR_RESPONSE,ConversationEvent.RESPONSE_RECEIVED):ConversationState.PROCESSING_RESPONSE,
 (ConversationState.WAITING_FOR_RESPONSE,ConversationEvent.SILENCE_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.WAITING_FOR_RESPONSE,ConversationEvent.CONFUSION_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.WAITING_FOR_RESPONSE,ConversationEvent.REPEATED_ANSWER_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.PROCESSING_RESPONSE,ConversationEvent.ANSWER_ACCEPTED):ConversationState.ASKING,
 (ConversationState.PROCESSING_RESPONSE,ConversationEvent.NEXT_QUESTION):ConversationState.ASKING,
 (ConversationState.PROCESSING_RESPONSE,ConversationEvent.CONFUSION_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.PROCESSING_RESPONSE,ConversationEvent.REPEATED_ANSWER_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.PROCESSING_RESPONSE,ConversationEvent.SILENCE_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.CLARIFYING,ConversationEvent.RETRY_REQUESTED):ConversationState.RETRYING,
 (ConversationState.CLARIFYING,ConversationEvent.ANSWER_ACCEPTED):ConversationState.ASKING,
 (ConversationState.CLARIFYING,ConversationEvent.RETRY_LIMIT_REACHED):ConversationState.ASKING,
 (ConversationState.RETRYING,ConversationEvent.QUESTION_ASKED):ConversationState.WAITING_FOR_RESPONSE,
 (ConversationState.RETRYING,ConversationEvent.RESPONSE_RECEIVED):ConversationState.PROCESSING_RESPONSE,
 (ConversationState.RETRYING,ConversationEvent.SILENCE_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.RETRYING,ConversationEvent.CONFUSION_DETECTED):ConversationState.CLARIFYING,
 (ConversationState.RETRYING,ConversationEvent.REPEATED_ANSWER_DETECTED):ConversationState.CLARIFYING,
}
for state in (ConversationState.GREETING,ConversationState.ASKING,ConversationState.WAITING_FOR_RESPONSE,
              ConversationState.PROCESSING_RESPONSE,ConversationState.CLARIFYING,ConversationState.RETRYING):
    _ALLOWED[state].update({ConversationEvent.CALL_ERROR,ConversationEvent.CANDIDATE_DISCONNECTED})
    _TRANSITIONS[(state,ConversationEvent.CALL_ERROR)]=ConversationState.FAILED
    _TRANSITIONS[(state,ConversationEvent.CANDIDATE_DISCONNECTED)]=ConversationState.COMPLETED
for state in (ConversationState.ASKING,ConversationState.WAITING_FOR_RESPONSE,ConversationState.CLARIFYING,ConversationState.RETRYING):
    _ALLOWED[state].add(ConversationEvent.HUMAN_HELP_REQUESTED)
    _TRANSITIONS[(state,ConversationEvent.HUMAN_HELP_REQUESTED)]=ConversationState.HUMAN_HANDOFF

@dataclass
class ConversationSession:
    candidate_id: Optional[str]=None
    session_id: Optional[str]=None
    state: ConversationState=ConversationState.IDLE
    question_index: int=0
    retry_count: int=0
    max_retries: int=2
    last_answer_fingerprint: Optional[str]=None
    accepted_answers: List[Dict[str,Any]]=field(default_factory=list)
    event_history: List[Dict[str,Any]]=field(default_factory=list)
    last_message: Optional[str]=None
    failure_reason: Optional[str]=None

    def transition(self,event: ConversationEvent, details: Optional[Dict[str,Any]]=None) -> ConversationState:
        key=(self.state,event)
        if event not in _ALLOWED.get(self.state,set()):
            raise ValueError(f"Event {event.value} is not allowed from state {self.state.value}")
        new_state=_TRANSITIONS.get(key)
        if new_state is None:
            raise ValueError(f"No transition defined for {self.state.value} + {event.value}")
        old=self.state
        self.state=new_state
        if event in {ConversationEvent.ANSWER_ACCEPTED,ConversationEvent.NEXT_QUESTION}:
            self.retry_count=0
        if event==ConversationEvent.CALL_ERROR:
            self.failure_reason=(details or {}).get("reason","Unspecified call error")
        self.event_history.append({"from":old.value,"event":event.value,"to":new_state.value,"details":details or {}})
        return new_state

    def to_dict(self) -> Dict[str,Any]:
        data=asdict(self)
        data["state"]=self.state.value
        return data
