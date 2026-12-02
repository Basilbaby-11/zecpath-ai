"""Run Day 26 scoring against the Day 25 batch JSON output."""
import argparse
import json
from pathlib import Path
from screening_scoring import ScreeningScoringEngine

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="DAY25_REAL_AUDIO_TEST_OUTPUT.json")
    parser.add_argument("--output", default="reports/DAY26_SCREENING_SCORE_OUTPUT.json")
    parser.add_argument("--candidate-id", default="CANDIDATE_TEST_001")
    parser.add_argument("--application-id", default="APPLICATION_TEST_001")
    args = parser.parse_args()
    input_path = Path(args.input)
    if not input_path.exists():
        raise SystemExit(f"Input not found: {input_path}. Copy the Day 25 JSON output here or pass --input.")
    records = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise SystemExit("Expected Day 25 batch output to be a JSON array.")
    config_path = Path("config/screening_scoring_weights.json")
    engine = ScreeningScoringEngine(config_path=str(config_path) if config_path.exists() else None)
    result = engine.score_screening(records, candidate_id=args.candidate_id, application_id=args.application_id)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=4, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "screening_score": result["screening_score"],
        "status": result["status"],
        "scored_question_count": result["scored_question_count"],
        "question_count": result["question_count"],
        "output": str(output_path)
    }, indent=2))

if __name__ == "__main__":
    main()
