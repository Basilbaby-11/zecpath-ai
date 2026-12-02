"""Decision-tree controller with bounded retries and polite recovery prompts."""
from __future__ import annotations
import hashlib, json
from typing import Any, Dict, Optional
from .state_machine import ConversationEvent, ConversationSession, ConversationState

DEFAULT_PROMPTS={
 "greeting":"Hello! I'm the Zecpath AI screening assistant. Is now a good time for a short screening conversation?",
 "silence_first":"I couldn't hear a response. Would you mind repeating your answer?",
 "silence_again":"No problem. Take your time. Would you like me to repeat the question?",
 "confusion":"I can rephrase that. Please answer in your own words; a brief example is also fine.",
 "repeated":"I may have heard the same response again. Could you add one new detail or give a specific example?",
 "retry_exhausted":"That's okay. I will mark this question for recruiter follow-up and move to the next one.",
 "call_error":"I'm sorry, but I'm having a technical issue. I will save the completed answers and end this call safely.",
 "handoff":"Of course. I'll mark that you would like help from a recruiter.",
 "thanks":"Thank you for your time. Your responses have been saved for recruiter review."
}
class ConversationFlowController:
    def __init__(self, session: Optional[ConversationSession]=None, prompts: Optional[Dict[str,str]]=None):
        self.session=session or ConversationSession()
        self.prompts={**DEFAULT_PROMPTS,**(prompts or {})}

    @staticmethod
    def _fingerprint(answer: str) -> str:
        normalized=" ".join((answer or "").lower().split())
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def start(self) -> Dict[str,Any]:
        self.session.transition(ConversationEvent.START_CALL)
        self.session.last_message=self.prompts["greeting"]
        return self._result("speak_greeting",self.session.last_message)

    def greeting_completed(self) -> Dict[str,Any]:
        self.session.transition(ConversationEvent.GREETING_COMPLETED)
        return self._result("ready_for_question",None)

    def ask_question(self, question: str) -> Dict[str,Any]:
        if self.session.state==ConversationState.ASKING:
            self.session.last_answer_fingerprint=None
            self.session.transition(ConversationEvent.QUESTION_ASKED,{"question_index":self.session.question_index})
        elif self.session.state==ConversationState.RETRYING:
            self.session.transition(ConversationEvent.QUESTION_ASKED,{"retry":True,"question_index":self.session.question_index})
        else:
            raise ValueError(f"Cannot ask a question while state is {self.session.state.value}")
        self.session.last_message=question
        return self._result("speak_question",question)

    def handle_response(self, answer: str, *, silence: bool=False, confused: bool=False,
                        repeated: bool=False, is_valid: bool=True, question_id: Optional[str]=None) -> Dict[str,Any]:
        if self.session.state not in {ConversationState.WAITING_FOR_RESPONSE,ConversationState.RETRYING}:
            raise ValueError(f"Cannot handle a response while state is {self.session.state.value}")
        if silence or not (answer or "").strip():
            event=ConversationEvent.SILENCE_DETECTED
            reason="silence"
        elif confused:
            event=ConversationEvent.CONFUSION_DETECTED
            reason="confusion"
        else:
            fp=self._fingerprint(answer)
            if repeated or (self.session.last_answer_fingerprint and fp==self.session.last_answer_fingerprint):
                event=ConversationEvent.REPEATED_ANSWER_DETECTED
                reason="repeated_answer"
            elif not is_valid:
                event=ConversationEvent.CONFUSION_DETECTED
                reason="unclear_or_incomplete"
            else:
                self.session.transition(ConversationEvent.RESPONSE_RECEIVED,{"question_id":question_id})
                self.session.transition(ConversationEvent.ANSWER_ACCEPTED,{"question_id":question_id})
                self.session.accepted_answers.append({"question_id":question_id or f"q{self.session.question_index+1}","answer":answer.strip()})
                self.session.last_answer_fingerprint=None
                self.session.question_index+=1
                self.session.last_message=None
                return self._result("answer_accepted",None,accepted=True)
        # State is WAITING or RETRYING. Move through processing when appropriate.
        if self.session.state==ConversationState.WAITING_FOR_RESPONSE and reason!="silence":
            # Response event is recorded before classifying an unclear/repeated response.
            self.session.transition(ConversationEvent.RESPONSE_RECEIVED,{"question_id":question_id})
            if reason=="confusion":
                self.session.transition(ConversationEvent.CONFUSION_DETECTED,{"reason":reason})
            else:
                self.session.transition(ConversationEvent.REPEATED_ANSWER_DETECTED,{"reason":reason})
        else:
            self.session.transition(event,{"reason":reason,"question_id":question_id})
        if answer and not silence:
            self.session.last_answer_fingerprint=self._fingerprint(answer)
        self.session.retry_count+=1
        if self.session.retry_count>self.session.max_retries:
            # Retry budget exhausted: log it and skip this question, not the whole call.
            self.session.transition(ConversationEvent.RETRY_LIMIT_REACHED,{"reason":reason})
            self.session.question_index+=1
            self.session.last_message=self.prompts["retry_exhausted"]
            return self._result("skip_question",self.session.last_message,accepted=False,review_required=True)
        if reason=="silence":
            message=self.prompts["silence_first"] if self.session.retry_count==1 else self.prompts["silence_again"]
        elif reason=="confusion":
            message=self.prompts["confusion"]
        else:
            message=self.prompts["repeated"]
        self.session.transition(ConversationEvent.RETRY_REQUESTED,{"reason":reason,"retry_count":self.session.retry_count})
        self.session.last_message=message
        return self._result("clarify_and_retry",message,accepted=False,retry_count=self.session.retry_count)

    def complete(self) -> Dict[str,Any]:
        if self.session.state!=ConversationState.ASKING:
            raise ValueError("Screening can only complete between questions.")
        self.session.transition(ConversationEvent.SCREENING_COMPLETED)
        self.session.last_message=self.prompts["thanks"]
        return self._result("complete_call",self.session.last_message)

    def technical_error(self, reason: str) -> Dict[str,Any]:
        self.session.transition(ConversationEvent.CALL_ERROR,{"reason":reason})
        self.session.last_message=self.prompts["call_error"]
        return self._result("end_call_safely",self.session.last_message,save_answers=True)

    def request_human_help(self) -> Dict[str,Any]:
        self.session.transition(ConversationEvent.HUMAN_HELP_REQUESTED)
        self.session.last_message=self.prompts["handoff"]
        return self._result("human_handoff",self.session.last_message)

    def disconnected(self) -> Dict[str,Any]:
        self.session.transition(ConversationEvent.CANDIDATE_DISCONNECTED)
        return self._result("save_and_close",None,save_answers=True)

    def _result(self,action: str,message: Optional[str],**extra) -> Dict[str,Any]:
        return {"action":action,"message":message,"state":self.session.state.value,
                "question_index":self.session.question_index,"retry_count":self.session.retry_count,
                **extra}
