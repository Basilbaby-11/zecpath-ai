import json
from pathlib import Path
from screening_reports.report_generator import ScreeningReportBuilder, export_json, export_pdf

def sample_inputs():
    day25=[
      {"audio_file":"a.wav","question":"What skills do you have?","stt_result":{"text":"I know Python and SQL."},
       "understanding_result":{"intents":["skills"],"entities":{"skills":["Python","SQL"],"experience":None,"availability":None,"salary_expectation":None},
        "is_complete":True,"is_vague":False,"missing_fields":[],"metadata":{"transcript_metadata":{"question_id":"q1"}}}},
      {"audio_file":"b.wav","question":"When can you join?","stt_result":{"text":"I can join in 30 days."},
       "understanding_result":{"intents":["availability"],"entities":{"skills":[],"experience":None,"availability":{"notice_period_days":30},"salary_expectation":None},
        "is_complete":True,"is_vague":False,"missing_fields":[],"metadata":{"transcript_metadata":{"question_id":"q2"}}}}
    ]
    day26={"candidate_id":"C001","application_id":"A001","screening_score":82.5,"status":"REVIEW_REQUIRED",
           "human_review_required":True,"scored_question_count":2,"question_scores":[
            {"question_id":"q1","score":90,"status":"scored","review_reasons":[]},
            {"question_id":"q2","score":75,"status":"scored","review_reasons":[]}]}
    day27={"candidate_id":"C001","communication_metrics":{"average_speaking_rate_wpm":130,"total_filler_count":2,"total_pause_count":1},
           "sentiment_summary":{"positive":1,"neutral":1,"negative":0},"potential_contradictions":[],
           "behavioral_indicators":{"hesitation_observed":True,"uncertainty_language_observed":False},
           "human_review_required":False}
    return day25,day26,day27

def test_report_combines_day25_day26_day27():
    d25,d26,d27=sample_inputs()
    report=ScreeningReportBuilder().build(d25,d26,d27)
    assert report["screening_overview"]["overall_screening_score"]==82.5
    assert len(report["key_answers"])==2
    assert report["recruiter_highlights"]["skill_confirmations"]==["Python","SQL"]
    assert report["recruiter_highlights"]["availability"]==[{"notice_period_days":30}]
    assert report["screening_overview"]["human_review_required"] is True

def test_missing_salary_and_experience_are_reported():
    d25,d26,d27=sample_inputs()
    report=ScreeningReportBuilder().build(d25,d26,d27)
    missing={x["field"] for x in report["missing_data"]}
    assert "salary_expectation" in missing
    assert "experience" in missing

def test_strengths_and_risks_have_evidence():
    d25,d26,d27=sample_inputs()
    report=ScreeningReportBuilder().build(d25,d26,d27)
    assert report["strengths"]
    assert any(x["title"]=="Hesitation indicators observed" for x in report["risks_and_review_items"])

def test_candidate_metadata_can_be_supplied():
    d25,d26,d27=sample_inputs()
    report=ScreeningReportBuilder().build(d25,d26,d27,candidate_name="Test Candidate",role_title="Junior AI Engineer")
    assert report["candidate"]["candidate_name"]=="Test Candidate"
    assert report["candidate"]["role_title"]=="Junior AI Engineer"

def test_json_export(tmp_path):
    d25,d26,d27=sample_inputs()
    report=ScreeningReportBuilder().build(d25,d26,d27)
    path=export_json(report,str(tmp_path/"report.json"))
    saved=json.loads(Path(path).read_text(encoding="utf-8"))
    assert saved["report_type"]=="AI Candidate Screening Report"

def test_pdf_export(tmp_path):
    d25,d26,d27=sample_inputs()
    report=ScreeningReportBuilder().build(d25,d26,d27)
    path=export_pdf(report,str(tmp_path/"report.pdf"))
    assert Path(path).exists() and Path(path).stat().st_size>1000

def test_empty_optional_sources_do_not_crash():
    report=ScreeningReportBuilder().build([],{}, {})
    assert report["screening_overview"]["overall_screening_score"] is None
    assert report["key_answers"]==[]

def test_invalid_day25_type_rejected():
    try:
        ScreeningReportBuilder().build({}, {}, {})
    except TypeError:
        return
    raise AssertionError("Expected TypeError for invalid Day 25 input")
