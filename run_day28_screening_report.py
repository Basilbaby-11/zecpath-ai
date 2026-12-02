"""Generate Day 28 recruiter-ready JSON and PDF reports from Day 25–27 outputs."""
import argparse, json
from pathlib import Path
from screening_reports.report_generator import ScreeningReportBuilder, export_json, export_pdf

def load_json(path):
    p=Path(path)
    if not p.exists():
        raise SystemExit(f"Required input not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--day25",default="reports/DAY25_REAL_AUDIO_TEST_OUTPUT.json")
    parser.add_argument("--day26",default="reports/DAY26_SCREENING_SCORE_OUTPUT.json")
    parser.add_argument("--day27",default="reports/DAY27_BEHAVIORAL_INDICATORS_REPORT.json")
    parser.add_argument("--json-output",default="reports/DAY28_AI_SCREENING_REPORT.json")
    parser.add_argument("--pdf-output",default="reports/DAY28_RECRUITER_SCREENING_REPORT.pdf")
    parser.add_argument("--candidate-name",default=None)
    parser.add_argument("--role-title",default=None)
    parser.add_argument("--candidate-id",default=None)
    args=parser.parse_args()
    records=load_json(args.day25)
    day26=load_json(args.day26)
    day27=load_json(args.day27)
    report=ScreeningReportBuilder().build(records,day26,day27,candidate_id=args.candidate_id,
                                           candidate_name=args.candidate_name,role_title=args.role_title)
    json_path=export_json(report,args.json_output)
    pdf_path=export_pdf(report,args.pdf_output)
    print(json.dumps({
        "report_type":report["report_type"],
        "candidate_id":report["candidate"]["candidate_id"],
        "overall_screening_score":report["screening_overview"]["overall_screening_score"],
        "screening_status":report["screening_overview"]["screening_status"],
        "answers_summarized":len(report["key_answers"]),
        "strengths":len(report["strengths"]),
        "risks_and_review_items":len(report["risks_and_review_items"]),
        "missing_data_items":len(report["missing_data"]),
        "json_report":json_path,
        "pdf_report":pdf_path
    },indent=2))

if __name__=="__main__":
    main()
