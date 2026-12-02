import json
from screening_scoring import ScreeningScoringEngine

def make_record(qid="q1", answer="I built a Python machine learning model and evaluated its performance.", intents=None,
                expected=None, complete=True, missing=None, eligible=True):
    return {
        "audio_file": qid + ".wav", "question": "Describe your technical project.", "status": "success",
        "stt_result": {"text": answer, "confidence_score": None},
        "understanding_result": {
            "intent": (intents or ["experience"])[0], "intents": intents or ["experience"],
            "is_off_topic": False, "is_complete": complete, "is_vague": False,
            "missing_fields": missing or [],
            "metadata": {"expected_intents": expected or ["experience"],
                         "turn_eligible_for_final_answer": eligible,
                         "transcript_metadata": {"question_id": qid, "speaker": "candidate", "text": answer}}
        }
    }

def test_scores_day25_shape_and_returns_explanations():
    result = ScreeningScoringEngine().score_screening([make_record()])
    q = result["question_scores"][0]
    assert q["status"] == "scored"
    assert 0 <= q["score"] <= 100
    assert q["parameter_scores"]["consistency"] is None
    assert "relevance" in q["parameter_evidence"]
    assert result["human_review_required"] is True

def test_off_topic_response_lowers_relevance():
    rec = make_record(intents=["salary_expectation"], expected=["experience"])
    q = ScreeningScoringEngine().score_question(rec)
    assert q["parameter_scores"]["relevance"] < 50

def test_unanswered_is_not_scored_as_zero():
    rec = make_record(answer="")
    result = ScreeningScoringEngine().score_screening([rec])
    assert result["screening_score"] is None
    assert result["unanswered_questions"] == ["q1"]
    assert result["status"] == "INSUFFICIENT_DATA"

def test_partial_turn_excluded():
    rec = make_record(eligible=False)
    q = ScreeningScoringEngine().score_question(rec)
    assert q["status"] == "needs_review"
    assert q["score"] is None

def test_custom_keyword_rubric_and_weights():
    engine = ScreeningScoringEngine(config={"parameter_weights":{"clarity":0.2,"relevance":0.4,"completeness":0.3,"consistency":0.1}})
    rec = make_record()
    q = engine.score_question(rec, {"expected_keywords":["python","model","evaluated"]})
    assert q["parameter_scores"]["relevance"] == 100.0
    assert abs(sum(q["effective_weights"].values()) - 1.0) < 0.001

def test_missing_fields_reduce_completeness_not_clarity():
    rec = make_record(complete=False, missing=["experience"])
    q = ScreeningScoringEngine().score_question(rec)
    assert q["parameter_scores"]["completeness"] < 100
    assert q["parameter_scores"]["clarity"] is not None

def test_config_loads(tmp_path):
    p = tmp_path / "weights.json"
    p.write_text(json.dumps({"version":"test","parameter_weights":{"clarity":1,"relevance":1,"completeness":1,"consistency":1}}))
    engine = ScreeningScoringEngine(config_path=str(p))
    assert engine.config["version"] == "test"
