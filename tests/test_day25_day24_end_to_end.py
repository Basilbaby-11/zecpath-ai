from intent_engine import AnswerUnderstandingEngine
from screening_ai.stt_service import STTResult, STTSegment
from screening_ai.transcript_normalizer import normalize_turn
from screening_ai.transcript_processor import clean_transcript

def test_actual_day24_cleaner_is_used():
    assert clean_transcript("um, i mean I built  a model") == "I built a model."

def test_actual_day24_normalizer_to_day25_engine():
    turn=normalize_turn("uh i worked with Python for 2 years",sequence_no=7,language="en-IN",question_id="q_experience")
    result=AnswerUnderstandingEngine().understand_turn(turn,"How much experience do you have?")
    assert result["entities"]["experience"]["duration_months"]==24
    assert result["metadata"]["transcript_metadata"]["turn_id"]==turn["turn_id"]
    assert result["metadata"]["transcript_metadata"]["text"]==turn["text"]
    assert result["metadata"]["turn_eligible_for_final_answer"] is True

def test_actual_day24_sttresult_dataclass_to_day25():
    stt=STTResult(text="I know Python and can join immediately.",language="en",segments=[STTSegment("I know Python and can join immediately.",0.0,2.0)])
    result=AnswerUnderstandingEngine().understand_stt_result(stt,"Which skills do you have?",question_id="q_skills",sequence_no=3)
    assert "Python" in result["entities"]["skills"]
    assert result["metadata"]["transcript_metadata"]["sequence_no"]==3

def test_day24_partial_turn_cannot_be_final_answer():
    turn=normalize_turn("I know Python",sequence_no=2,partial=True,question_id="q_skills")
    result=AnswerUnderstandingEngine().understand_turn(turn,"Which skills do you have?")
    assert result["is_complete"] is False
    assert result["metadata"]["turn_eligible_for_final_answer"] is False

def test_day24_silence_turn_cannot_be_final_answer():
    turn=normalize_turn(" ",sequence_no=3,silence_detected=True)
    result=AnswerUnderstandingEngine().understand_turn(turn,"Which skills do you have?")
    assert result["is_complete"] is False
    assert result["is_vague"] is True
