"""Deterministic simulated screening calls using the Day 29 controller and Day 25/26 engines."""
import json
from pathlib import Path
from conversation_flow import ConversationFlowController, ConversationSession
from intent_engine import AnswerUnderstandingEngine
from screening_scoring import ScreeningScoringEngine

def simulate_call(candidate_id, turns):
    flow=ConversationFlowController(ConversationSession(candidate_id=candidate_id,session_id=f"{candidate_id}_SIM"))
    understanding_engine=AnswerUnderstandingEngine(semantic=False)
    scoring_engine=ScreeningScoringEngine()
    events=[flow.start(),flow.greeting_completed()]
    evaluated=[]
    for turn in turns:
        question=turn["question"]
        qid=turn["question_id"]
        events.append(flow.ask_question(question))
        if turn.get("initial_condition")=="silence":
            events.append(flow.handle_response("",silence=True,question_id=qid))
            events.append(flow.ask_question(question))
        elif turn.get("initial_condition")=="confusion":
            events.append(flow.handle_response(turn.get("initial_answer",""),confused=True,question_id=qid))
            events.append(flow.ask_question(question))
        elif turn.get("initial_condition")=="repeated":
            events.append(flow.handle_response(turn.get("initial_answer",""),repeated=True,question_id=qid))
            events.append(flow.ask_question(question))
        answer=turn["answer"]
        events.append(flow.handle_response(answer,question_id=qid))
        understanding=understanding_engine.understand(answer,question)
        record={"question":question,"question_id":qid,"status":"success",
                "stt_result":{"text":answer},"understanding_result":understanding}
        score=scoring_engine.score_question(record)
        evaluated.append({"question_id":qid,"intents":understanding.get("intents"),
                          "complete":understanding.get("is_complete"),
                          "missing_fields":understanding.get("missing_fields"),
                          "score":score.get("score"),"status":score.get("status")})
    events.append(flow.complete())
    return {"candidate_id":candidate_id,"final_state":flow.session.state.value,
            "accepted_answer_count":len(flow.session.accepted_answers),
            "retry_events":sum(1 for e in flow.session.event_history if e["event"] in
                               ("SILENCE_DETECTED","CONFUSION_DETECTED","REPEATED_ANSWER_DETECTED")),
            "event_count":len(flow.session.event_history),
            "question_evaluations":evaluated,"actions":events}

def main():
    calls=[
      simulate_call("SIM_CANDIDATE_001",[
        {"question_id":"q1","question":"What programming skills do you have?",
         "answer":"I use Python, SQL and FastAPI for backend development."},
        {"question_id":"q2","question":"Tell me about your experience.",
         "initial_condition":"silence","answer":"I completed a six-month software development internship."},
        {"question_id":"q3","question":"When can you join?",
         "initial_condition":"confusion","initial_answer":"I am not sure what you mean.",
         "answer":"I can join within 30 days."}
      ]),
      simulate_call("SIM_CANDIDATE_002",[
        {"question_id":"q1","question":"Which programming language do you use?",
         "answer":"I use Python for data analysis."},
        {"question_id":"q2","question":"What project have you built?",
         "initial_condition":"repeated","initial_answer":"I use Python for data analysis.",
         "answer":"I built a machine learning project to classify customer feedback."}
      ])
    ]
    output={"simulation_type":"offline deterministic test; no real calls placed",
            "calls":calls,
            "summary":{"calls_simulated":len(calls),
                       "calls_completed":sum(c["final_state"]=="COMPLETED" for c in calls),
                       "accepted_answers":sum(c["accepted_answer_count"] for c in calls),
                       "recovery_events":sum(c["retry_events"] for c in calls)}}
    path=Path("reports/DAY30_SIMULATED_CALL_RESULTS.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({**output["summary"],"output":str(path)},indent=2))
if __name__=="__main__": main()
