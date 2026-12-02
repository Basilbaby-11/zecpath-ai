"""Simulate a short Day 29 screening conversation without placing a phone call."""
import json
from pathlib import Path
from conversation_flow import ConversationFlowController, ConversationSession

def main():
    controller=ConversationFlowController(ConversationSession(candidate_id="DEMO_CANDIDATE",session_id="DAY29_DEMO"))
    trace=[]
    trace.append(controller.start())
    trace.append(controller.greeting_completed())
    trace.append(controller.ask_question("Tell me about your Python experience."))
    trace.append(controller.handle_response("",silence=True,question_id="q1"))
    trace.append(controller.ask_question("Tell me about your Python experience."))
    trace.append(controller.handle_response("I used Python in my final-year project.",question_id="q1"))
    trace.append(controller.ask_question("What project did you build?"))
    trace.append(controller.handle_response("I built a synthetic data evaluation system.",question_id="q2"))
    trace.append(controller.complete())
    output={"session":controller.session.to_dict(),"actions":trace}
    path=Path("reports/DAY29_CONVERSATION_DEMO_TRACE.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({"final_state":controller.session.state.value,
                      "accepted_answers":len(controller.session.accepted_answers),
                      "events_recorded":len(controller.session.event_history),
                      "trace_output":str(path)},indent=2))
if __name__=="__main__": main()
