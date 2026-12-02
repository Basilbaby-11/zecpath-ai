import pytest
from intent_engine import AnswerUnderstandingEngine

@pytest.fixture
def engine():
    return AnswerUnderstandingEngine()

def test_multi_intent(engine):
    r = engine.understand('I know Python and SQL, completed a 6 month internship, can join immediately and expect ₹25,000 per month.', 'Tell me your skills, experience, availability and salary expectations')
    assert set(r['intents']) == {'skills', 'experience', 'availability', 'salary_expectation'}
    assert r['entities']['skills'] == ['Python', 'SQL']
    assert r['entities']['experience']['duration_months'] == 6
    assert r['entities']['availability']['status'] == 'immediate'
    assert r['entities']['salary_expectation'] == {'amount': 25000, 'currency': 'INR', 'period': 'monthly'}
    assert r['is_complete']

def test_off_topic(engine):
    r = engine.understand('I can join immediately.', 'Which programming skills do you have?')
    assert r['is_off_topic'] and not r['is_complete']

def test_missing(engine):
    r = engine.understand('I know Python.', 'What is your salary expectation?')
    assert 'salary_expectation' in r['missing_fields']

def test_vague(engine):
    r = engine.understand('Maybe', 'When can you join?')
    assert r['is_vague'] and not r['is_complete']

def test_salary_lpa(engine):
    r = engine.understand('My expected salary is 5 LPA.', 'What is your expected salary?')
    assert r['entities']['salary_expectation']['amount'] == 500000
    assert r['entities']['salary_expectation']['period'] == 'yearly'

def test_no_salary_from_experience(engine):
    r = engine.understand('I have 2 years of experience.', 'How much experience do you have?')
    assert r['entities']['salary_expectation'] is None

def test_no_negative_skill(engine):
    r = engine.understand("I don't know Python but I know SQL.", 'What skills do you have?')
    assert r['entities']['skills'] == ['SQL']

def test_empty_answer(engine):
    r = engine.understand('', 'What skills do you have?')
    assert not r['is_complete'] and r['missing_fields'] == ['skills']

def test_unknown_question_abstains(engine):
    r = engine.understand('I like solving problems.', 'Tell me about yourself')
    assert not r['is_off_topic']

def test_relative_availability(engine):
    r = engine.understand('I can join after 30 days.', 'When can you join?')
    assert r['entities']['availability'] == {'status': 'relative', 'value': 30, 'unit': 'day'}

def test_confidence_not_fabricated(engine):
    assert engine.understand('Python', 'Skills?')['confidence'] is None

def test_type_validation(engine):
    with pytest.raises(TypeError):
        engine.understand(None, 'Skills?')


def test_day24_raw_stt_result_integration(engine):
    stt={"text":"I have two years of Python experience.","language":"en","segments":[{"start":0.0,"end":2.4,"text":"I have two years of Python experience."}],"confidence_score":None,"silence_detected":False}
    r=engine.understand_stt_result(stt,"How much experience do you have?",question_id="q_exp")
    assert r["entities"]["experience"]["duration_months"]==24
    assert r["metadata"]["transcript_metadata"]["source"]=="day24_stt_result"
    assert r["metadata"]["transcript_metadata"]["question_id"]=="q_exp"

def test_day24_normalized_turn_integration(engine):
    turn={"turn_id":"turn-1","sequence_no":1,"speaker":"candidate","question_id":"q_skills","text":"I use Python.","normalized_text":"I use Python.","language":"en-IN","timestamp":"2026-11-10T10:00:00Z","confidence_score":None,"confidence_source":"faster-whisper","completion_status":"complete","interrupted":False,"partial":False,"silence_detected":False}
    r=engine.understand_turn(turn,"Which technical skills do you have?")
    assert "Python" in r["entities"]["skills"] and r["metadata"]["transcript_metadata"]["turn_id"]=="turn-1"
    assert r["metadata"]["turn_eligible_for_final_answer"] is True

def test_partial_day24_turn_not_complete(engine):
    turn={"speaker":"candidate","text":"I have worked with Python","normalized_text":"I have worked with Python","partial":True}
    r=engine.understand_turn(turn,"Which technical skills do you have?")
    assert not r["is_complete"] and not r["metadata"]["turn_eligible_for_final_answer"]

def test_non_candidate_turn_not_complete(engine):
    r=engine.understand_turn({"speaker":"ai_agent","text":"Which skills do you have?"},"Which technical skills do you have?")
    assert not r["is_complete"] and r["metadata"]["turn_eligible_for_final_answer"] is False

def test_semantic_classifier_with_injected_model():
    import numpy as np
    from intent_engine.semantic_intent_classifier import SemanticIntentClassifier
    class FakeModel:
        def encode(self,texts,convert_to_numpy=True):
            return np.asarray([[1.,0.] if any(w in t.lower() for w in ["python","technical","programming"]) else [0.,1.] for t in texts])
    semantic=SemanticIntentClassifier(model=FakeModel(),threshold=0.5)
    assert "skills" in semantic.classify("My technical programming background")
    assert semantic.classify("")==["unknown"]
