import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.communication_scoring import CommunicationScoringModel

def test_score_range():
    r=CommunicationScoringModel().score("First, I planned the task. Then I developed the solution. As a result, we completed it.")
    assert 0 <= r.overall_score <= 100

def test_empty_transcript_not_assessable():
    r=CommunicationScoringModel().score("")
    assert r.overall_score==0
    assert any("not assessable" in x for x in r.limitations)

def test_filler_detection():
    r=CommunicationScoringModel().score("Um, I, uh, developed a small project.")
    assert r.filler_word_count>=2

def test_short_answer_flag():
    r=CommunicationScoringModel().score("I like communication and teamwork.")
    assert r.normalization_applied

def test_weight_normalization():
    m=CommunicationScoringModel({"fluency":2,"grammar":2,"vocabulary":1,"clarity":3,"answer_structure":2})
    assert round(sum(m.weights.values()),8)==1.0
