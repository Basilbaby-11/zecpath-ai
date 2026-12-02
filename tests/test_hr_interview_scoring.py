import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.hr_interview_scoring import HRInterviewScoringEngine

def q(qid,rel=80,comm=70,conf=None,cons=90):
    return {"question_id":qid,"answer_relevance":rel,"communication_score":comm,
            "confidence_evidence":conf or {"relevant":True,"specific_example":True,"action_described":True,"outcome_described":False},
            "consistency_score":cons}

def test_weight_configuration_sums_to_one():
    e=HRInterviewScoringEngine()
    assert round(sum(e.weights.values()),8)==1

def test_question_score_and_explanation():
    r=HRInterviewScoringEngine().score_question(q("Q1"))
    assert 0<=r.score<=100
    assert "communication" in r.component_scores
    assert r.weighted_contributions

def test_missing_components_are_renormalized_not_zeroed():
    r=HRInterviewScoringEngine().score_question({"question_id":"Q2","answer_relevance":80})
    assert r.score==80
    assert set(r.missing_components)=={"communication","confidence_evidence","consistency"}

def test_interview_aggregation_equal_question_weight():
    e=HRInterviewScoringEngine()
    report=e.score_interview("C1","I1",[q("Q1"),q("Q2"),q("Q3")])
    assert report.answered_question_count==3
    assert report.coverage_percent==100
    assert report.overall_score is not None

def test_no_scored_answers_not_assessable():
    report=HRInterviewScoringEngine().score_interview("C1","I1",[{"question_id":"Q1"}])
    assert report.overall_score is None
    assert report.rating_label=="NOT_ASSESSABLE"

def test_longer_interview_does_not_weight_questions_by_length():
    e=HRInterviewScoringEngine()
    a=e.score_interview("C","I",[q("Q1",100,100,{"relevant":True,"specific_example":True,"action_described":True,"outcome_described":True},100)])
    b=e.score_interview("C","I",[q("Q1",100,100,{"relevant":True,"specific_example":True,"action_described":True,"outcome_described":True},100),
                                 q("Q2",0,0,{"relevant":False},0)])
    assert a.overall_score==100
    assert b.overall_score<100
