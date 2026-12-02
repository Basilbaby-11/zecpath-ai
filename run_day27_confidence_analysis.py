"""Run Day 27 communication signal analysis on Day 25 batch JSON."""
import argparse, json
from pathlib import Path
from confidence_analysis import ConfidenceSignalAnalyzer

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",default="reports/DAY25_REAL_AUDIO_TEST_OUTPUT.json")
    parser.add_argument("--output",default="reports/DAY27_BEHAVIORAL_INDICATORS_REPORT.json")
    parser.add_argument("--candidate-id",default="CANDIDATE_TEST_001")
    parser.add_argument("--session-id",default="SCREENING_TEST_001")
    args=parser.parse_args()
    source=Path(args.input)
    if not source.exists(): raise SystemExit(f"Input not found: {source}")
    records=json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(records,list): raise SystemExit("Expected Day 25 batch output as a JSON array.")
    cfg=Path("config/confidence_signal_config.json")
    engine=ConfidenceSignalAnalyzer(config_path=str(cfg) if cfg.exists() else None)
    report=engine.analyze_screening(records,candidate_id=args.candidate_id,screening_session_id=args.session_id)
    target=Path(args.output); target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,indent=4,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({
      "questions_analyzed":len(report["question_analysis"]),
      "average_speaking_rate_wpm":report["communication_metrics"]["average_speaking_rate_wpm"],
      "sentiment_summary":report["sentiment_summary"],
      "potential_contradictions":len(report["potential_contradictions"]),
      "human_review_required":report["human_review_required"],
      "output":str(target)
    },indent=2))
if __name__=="__main__": main()
