import pytest
from conversation_flow import ConversationFlowController, ConversationSession, ConversationState

def ready_controller(max_retries=2):
    c=ConversationFlowController(ConversationSession(max_retries=max_retries))
    c.start()
    c.greeting_completed()
    c.ask_question("Tell me about your Python experience.")
    return c

def test_happy_path_and_completion():
    c=ready_controller()
    out=c.handle_response("I used Python for my final-year project.",question_id="q1")
    assert out["action"]=="answer_accepted"
    assert out["state"]=="ASKING"
    assert len(c.session.accepted_answers)==1
    done=c.complete()
    assert done["state"]=="COMPLETED"

def test_silence_prompts_polite_retry():
    c=ready_controller()
    out=c.handle_response("",silence=True,question_id="q1")
    assert out["action"]=="clarify_and_retry"
    assert "repeat" in out["message"].lower()
    assert out["state"]=="RETRYING"

def test_confusion_rephrases_question():
    c=ready_controller()
    out=c.handle_response("I don't understand.",confused=True,question_id="q1")
    assert out["action"]=="clarify_and_retry"
    assert "rephrase" in out["message"].lower()

def test_repeated_answer_triggers_follow_up():
    c=ready_controller()
    c.handle_response("I know Python.",question_id="q1")
    c.ask_question("What project did you build?")
    # Repeated flag is normally produced by upstream answer comparison.
    out=c.handle_response("I know Python.",repeated=True,question_id="q2")
    assert out["action"]=="clarify_and_retry"
    assert "specific example" in out["message"].lower()

def test_retry_limit_skips_question_and_continues():
    c=ready_controller(max_retries=1)
    first=c.handle_response("",silence=True,question_id="q1")
    assert first["state"]=="RETRYING"
    c.ask_question("Tell me about your Python experience.")
    second=c.handle_response("",silence=True,question_id="q1")
    assert second["action"]=="skip_question"
    assert second["state"]=="ASKING"
    assert second["review_required"] is True
    next_q=c.ask_question("What is your notice period?")
    assert next_q["state"]=="WAITING_FOR_RESPONSE"

def test_technical_error_saves_existing_answers_and_closes():
    c=ready_controller()
    c.handle_response("I used Python.",question_id="q1")
    out=c.technical_error("TTS provider unavailable")
    assert out["state"]=="FAILED"
    assert out["save_answers"] is True
    assert c.session.failure_reason=="TTS provider unavailable"

def test_candidate_can_request_human_help():
    c=ready_controller()
    out=c.request_human_help()
    assert out["state"]=="HUMAN_HANDOFF"
    assert out["action"]=="human_handoff"

def test_disconnect_saves_and_closes():
    c=ready_controller()
    out=c.disconnected()
    assert out["state"]=="COMPLETED"
    assert out["save_answers"] is True

def test_invalid_transition_is_rejected():
    session=ConversationSession()
    with pytest.raises(ValueError):
        session.transition(__import__("conversation_flow").ConversationEvent.ANSWER_ACCEPTED)

def test_session_is_serializable():
    c=ready_controller()
    data=c.session.to_dict()
    assert data["state"]=="WAITING_FOR_RESPONSE"
    assert isinstance(data["event_history"],list)


def test_same_unclear_answer_repeated_during_retry_is_detected():
    c=ready_controller()
    first=c.handle_response("I don't know.",is_valid=False,question_id="q1")
    assert first["action"]=="clarify_and_retry"
    second=c.handle_response("I don't know.",question_id="q1")
    assert second["action"]=="clarify_and_retry"
    assert "same response" in second["message"].lower()

def test_same_short_answer_on_a_different_question_is_not_auto_duplicate():
    c=ready_controller()
    c.handle_response("Python.",question_id="q1")
    c.ask_question("Which language did you use?")
    second=c.handle_response("Python.",question_id="q2")
    assert second["action"]=="answer_accepted"
