import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.behavioral_signal_analyzer import BehavioralSignalAnalyzer, ConfidenceAnalyzer, SentimentScoringEngine, ContradictionAnalyzer

def test_uncertainty_and_repetition():
    r=ConfidenceAnalyzer().analyze_hesitation("I think, I think we can do it, maybe.")
    assert r["repeated_word_count"]>=1 and r["uncertainty_phrase_count"]>=1

def test_pause_timestamps():
    r=ConfidenceAnalyzer().analyze_hesitation("I built a model",[
      {"word":"I","start":0,"end":.2},{"word":"built","start":.4,"end":.8},
      {"word":"a","start":3.2,"end":3.3},{"word":"model","start":3.4,"end":3.8}])
    assert r["long_pause_count"]==1

def test_sentiment():
    assert SentimentScoringEngine().score("We successfully improved the result.").label=="POSITIVE"

def test_contradiction_flag():
    assert ContradictionAnalyzer().analyze(["I can work remotely.","I cannot work remotely."])

def test_evidence_score_and_review():
    r=BehavioralSignalAnalyzer().analyze("I developed a feature.",response_evidence={
      "relevant":True,"specific_example":True,"action_described":True,"outcome_described":False})
    assert r.response_evidence_score==75 and r.recruiter_review_required
