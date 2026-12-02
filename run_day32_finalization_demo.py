"""Day 32 deterministic end-to-end screening demo.

Uses the supplied Day 25 transcript fixture; it does not place a call or invoke
live microphone/telephony capture. Every transcript passes Day 31 safety gates
before Day 25 understanding and Day 26 scoring.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from edge_case_handler.pipeline import EdgeCasePipeline
from intent_engine.answer_understanding import AnswerUnderstandingEngine
from screening_scoring.scoring_engine import ScreeningScoringEngine
from screening_reports.report_generator import ScreeningReportBuilder, export_json, export_pdf


def duration_from_segments(stt: dict):
    ends = [float(s["end"]) for s in (stt.get("segments") or [])
            if isinstance(s, dict) and isinstance(s.get("end"), (int, float))]
    return max(ends) if ends else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="reports\\DAY25_REAL_AUDIO_TEST_OUTPUT.json")
    parser.add_argument("--candidate-id", default="DAY32_DEMO_CANDIDATE_001")
    parser.add_argument("--application-id", default="DAY32_DEMO_APPLICATION_001")
    parser.add_argument("--role", default="AI Engineer")
    args = parser.parse_args()
    input_path = Path(args.input)
    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")
    records = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(records, list) or not records:
        raise SystemExit("Input must be a non-empty JSON array of Day 25 records.")

    edge_pipeline = EdgeCasePipeline(max_retries=2)
    understanding_engine = AnswerUnderstandingEngine(semantic=False)
    scoring_engine = ScreeningScoringEngine(
        config_path="config/screening_scoring_weights.json"
        if Path("config/screening_scoring_weights.json").exists() else None
    )
    processed, edge_decisions = [], []
    for index, source in enumerate(records, start=1):
        stt = source.get("stt_result") or {}
        raw_text = stt.get("text") or ""
        meta = source.get("understanding_result", {}).get("metadata", {}).get("transcript_metadata", {})
        qid = str(meta.get("question_id") or source.get("audio_file") or f"q{index}")
        edge = edge_pipeline.evaluate(
            question_id=qid, transcript=raw_text,
            duration_seconds=duration_from_segments(stt),
            stt_confidence=stt.get("confidence_score"),
            declared_language=stt.get("language"), detected_language=stt.get("language"),
            stt_failed=source.get("status") not in (None, "success"),
        )
        edge_decisions.append({"question_id": qid, "question": source.get("question"),
                               "action": edge.get("action"), "scoreable": bool(edge.get("scoreable")),
                               "reason": edge.get("reason")})
        if edge.get("scoreable"):
            understanding = understanding_engine.understand(
                raw_text, source.get("question") or "",
                transcript_metadata={"question_id": qid, "speaker": "candidate",
                                     "language": stt.get("language"), "partial": False,
                                     "interrupted": False,
                                     "silence_detected": bool(stt.get("silence_detected", False))})
            processed.append({**source, "status": "success", "stt_result": stt,
                              "understanding_result": understanding})
        else:
            processed.append({**source, "status": "needs_review", "stt_result": stt,
                              "understanding_result": source.get("understanding_result") or {}})

    score = scoring_engine.score_screening(processed, candidate_id=args.candidate_id,
                                           application_id=args.application_id)
    report = ScreeningReportBuilder().build(
        processed, score, None, candidate_id=args.candidate_id,
        role_title=args.role, application_id=args.application_id)
    report["day32_workflow"] = {
        "steps": ["Load Day 25 transcript fixture", "Apply Day 31 edge-case safety gates",
                  "Run Day 25 answer understanding on scoreable turns",
                  "Run Day 26 explainable screening scoring",
                  "Generate recruiter-facing screening report"],
        "edge_case_decisions": edge_decisions,
        "edge_case_accepted_count": sum(x["scoreable"] for x in edge_decisions),
        "edge_case_review_or_retry_count": sum(not x["scoreable"] for x in edge_decisions),
        "execution_mode": "deterministic offline demonstration using supplied transcript fixture",
        "live_call_placed": False, "automatic_hiring_decision": False}

    out_json = Path("reports/DAY32_LIVE_DEMO_OUTPUT.json")
    out_pdf = Path("reports/DAY32_SCREENING_AI_EVALUATION_REPORT.pdf")
    out_md = Path("reports/DAY32_SCREENING_AI_EVALUATION_REPORT.md")
    export_json(report, str(out_json))
    export_pdf(report, str(out_pdf))
    action_counts = {}
    for item in edge_decisions:
        action_counts[item["action"]] = action_counts.get(item["action"], 0) + 1
    md = f"""# Day 32 – Screening AI Evaluation Report

## Execution summary

- Candidate ID: `{args.candidate_id}`
- Application ID: `{args.application_id}`
- Role: {args.role}
- Input transcript records: {len(records)}
- Edge-case accepted for screening review: {report['day32_workflow']['edge_case_accepted_count']}
- Edge-case retry/review/follow-up: {report['day32_workflow']['edge_case_review_or_retry_count']}
- Scored questions: {score.get('scored_question_count', 0)}
- Screening score: {score.get('screening_score')}
- Screening status: `{score.get('status')}`
- Human review required: `{score.get('human_review_required')}`

## Edge-case decisions

| Question | Action | Scoreable | Reason |
|---|---|---:|---|
"""
    for item in edge_decisions:
        md += f"| {item['question_id']} | {item['action']} | {item['scoreable']} | {item['reason'] or 'Quality checks passed'} |\n"
    md += "\n## Question-level scoring\n\n| Question | Status | Score | Human review |\n|---|---|---:|---|\n"
    for item in score.get("question_scores", []):
        md += f"| {item.get('question_id')} | {item.get('status')} | {item.get('score')} | {item.get('review_required', item.get('status') != 'scored')} |\n"
    md += """

## Evaluation interpretation

This is an integration smoke test using the supplied Day 25 transcript fixture. It demonstrates the software hand-off between Day 31 edge-case checks, Day 25 answer understanding, Day 26 scoring and Day 28 recruiter-report generation.

It is **not** a live telephony demonstration, production deployment, validated hiring assessment, or measure of model accuracy. Missing/unusable turns are not converted to zero competence scores. The scoring result is decision support only; recruiters retain final decision authority. Communication-style indicators must not be used as standalone hiring criteria.

## Reproduction

```powershell
python run_day32_finalization_demo.py
python -m pytest tests -q
```

## Output files

- `reports/DAY32_LIVE_DEMO_OUTPUT.json`
- `reports/DAY32_SCREENING_AI_EVALUATION_REPORT.pdf`
- `reports/DAY32_SCREENING_AI_EVALUATION_REPORT.md`
"""
    out_md.write_text(md, encoding="utf-8")
    print(json.dumps({"day": 32, "input_records": len(records),
                      "edge_case_actions": action_counts,
                      "scored_questions": score.get("scored_question_count"),
                      "screening_score": score.get("screening_score"),
                      "screening_status": score.get("status"),
                      "human_review_required": score.get("human_review_required"),
                      "outputs": [str(out_json), str(out_pdf), str(out_md)],
                      "live_call_placed": False}, indent=2))

if __name__ == "__main__":
    main()
