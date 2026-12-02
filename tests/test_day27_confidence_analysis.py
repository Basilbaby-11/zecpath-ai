from confidence_analysis import ConfidenceSignalAnalyzer

def record(qid,text,start=0,end=10,segments=None):
    return {"audio_file":qid+".wav","question":"Tell me about your experience.","status":"success",
      "stt_result":{"text":text,"segments":segments if segments is not None else [{"text":text,"start":start,"end":end}]},
      "understanding_result":{"metadata":{"turn_eligible_for_final_answer":True,
        "transcript_metadata":{"question_id":qid,"speaker":"candidate","text":text}}}}

def test_measures_word_count_duration_and_pace():
    out=ConfidenceSignalAnalyzer().analyze_answer(record("q1","I successfully completed a Python project.",0,12))
    assert out["word_count"]==6
    assert out["duration_seconds"]==12
    assert out["speaking_rate_wpm"]==30

def test_detects_filler_words_and_uncertainty():
    out=ConfidenceSignalAnalyzer().analyze_answer(record("q1","Um, I think I am not sure about this.",0,8))
    assert out["hesitation"]["filler_count"]>=1
    assert out["uncertainty"]["count"]>=1

def test_sentiment_uses_lexical_indicators():
    positive=ConfidenceSignalAnalyzer().analyze_answer(record("q1","I successfully completed the project and learned a lot."))
    negative=ConfidenceSignalAnalyzer().analyze_answer(record("q2","I struggled with a difficult problem and failed."))
    assert positive["sentiment"]["label"]=="positive"
    assert negative["sentiment"]["label"]=="negative"

def test_detects_pause_gaps_from_segments():
    segs=[{"text":"First part","start":0,"end":2},{"text":"Second part","start":4.5,"end":6}]
    out=ConfidenceSignalAnalyzer().analyze_answer(record("q1","First part. Second part.",segments=segs))
    assert out["hesitation"]["pause_count"]==1
    assert out["hesitation"]["pauses"][0]["duration_seconds"]==2.5

def test_flags_conflicting_skill_claims_across_answers():
    records=[record("q1","I know Python and use SQL."),
             record("q2","I do not know Python, but I know Java.")]
    flags=ConfidenceSignalAnalyzer().detect_contradictions(records)
    assert any(x["topic"]=="python" for x in flags)

def test_no_contradiction_for_single_answer():
    assert ConfidenceSignalAnalyzer().detect_contradictions([record("q1","I know Python.")])==[]

def test_screening_report_shape_and_safeguards():
    report=ConfidenceSignalAnalyzer().analyze_screening([record("q1","I successfully completed a project.")])
    assert "behavioral_indicators" in report
    assert "potential_contradictions" in report
    assert "not a measure" in report["interpretation_note"]

def test_failed_record_is_not_analyzed():
    out=ConfidenceSignalAnalyzer().analyze_answer({"audio_file":"bad.wav","status":"failed"})
    assert out["status"]=="unavailable"
