import json
from pathlib import Path
from screening_optimization.evaluator import evaluate_benchmark, optimize_triage, run_day30_evaluation
from intent_engine.answer_understanding import AnswerUnderstandingEngine

def test_benchmark_intent_accuracy_is_reported():
    data=json.loads(Path("data/day30_human_labeled_benchmark.json").read_text(encoding="utf-8"))
    result=evaluate_benchmark(data["scenarios"],AnswerUnderstandingEngine(semantic=False))
    assert result["scenario_count"]==20
    assert 0 <= result["target_intent_inclusion_accuracy"] <= 1
    assert result["per_intent_metrics"]

def test_expanded_availability_synonym_is_detected():
    result=AnswerUnderstandingEngine(semantic=False).understand(
        "I need two weeks before joining.","When can you start?")
    assert "availability" in result["intents"]

def test_salary_classifier_does_not_fire_on_generic_expect():
    result=AnswerUnderstandingEngine(semantic=False).understand(
        "I expect to learn quickly and contribute to the team.","Tell me about your work style.")
    assert "salary_expectation" not in result["intents"]

def test_low_score_routes_to_human_review_not_rejection():
    route=optimize_triage({"question_id":"q1","status":"scored","score":20},
                          {"intents":["skills"],"is_complete":True,"missing_fields":[]},
                          review_threshold=65)
    assert route["route"]=="HUMAN_REVIEW"
    assert route["automatic_rejection"] is False

def test_missing_fields_route_to_follow_up():
    route=optimize_triage({"question_id":"q1","status":"scored","score":90},
                          {"intents":["experience"],"is_complete":False,"missing_fields":["duration"]})
    assert route["route"]=="FOLLOW_UP"

def test_unknown_intent_routes_to_human_review():
    route=optimize_triage({"question_id":"q1","status":"scored","score":95},
                          {"intents":["unknown"],"is_complete":True,"missing_fields":[]})
    assert route["route"]=="HUMAN_REVIEW"

def test_unanswered_is_not_scored_or_rejected():
    route=optimize_triage({"question_id":"q1","status":"unanswered","score":None},
                          {"intents":["unknown"],"is_complete":False,"missing_fields":["answer"]})
    assert route["route"]=="FOLLOW_UP"
    assert route["automatic_rejection"] is False

def test_day30_report_runs_and_writes_file(tmp_path):
    out=tmp_path/"day30.json"
    report=run_day30_evaluation(
      "data/day30_human_labeled_benchmark.json",
      "reports/DAY25_REAL_AUDIO_TEST_OUTPUT.json",
      "reports/DAY26_SCREENING_SCORE_OUTPUT.json",
      "reports/DAY27_BEHAVIORAL_INDICATORS_REPORT.json",
      str(out))
    assert out.exists()
    assert report["real_sample_smoke_test"]["day25_answers"]==3
    assert report["optimization"]["scoring_threshold"]==65.0
    assert report["optimization"]["automatic_rejections"]==0
    assert len(report["optimization"]["threshold_sweep"])==4
    assert report["benchmark"]["human_vs_ai_route_comparison"]["route_agreement"]==1.0

def test_human_labelled_route_comparison_contains_all_scenarios():
    data=json.loads(Path("data/day30_human_labeled_benchmark.json").read_text(encoding="utf-8"))
    from screening_optimization.evaluator import run_day30_evaluation
    report=run_day30_evaluation("data/day30_human_labeled_benchmark.json",
      "reports/DAY25_REAL_AUDIO_TEST_OUTPUT.json",
      "reports/DAY26_SCREENING_SCORE_OUTPUT.json",
      "reports/DAY27_BEHAVIORAL_INDICATORS_REPORT.json",
      "reports/DAY30_TEST_TEMP.json")
    assert len(report["benchmark"]["route_comparison_rows"])==len(data["scenarios"])
    Path("reports/DAY30_TEST_TEMP.json").unlink(missing_ok=True)


def test_simulated_call_recovers_from_silence():
    from run_day30_simulated_calls import simulate_call
    result=simulate_call("TEST_CALL",[
      {"question_id":"q1","question":"When can you join?",
       "initial_condition":"silence","answer":"I can join immediately."}
    ])
    assert result["final_state"]=="COMPLETED"
    assert result["accepted_answer_count"]==1
    assert result["retry_events"]==1
