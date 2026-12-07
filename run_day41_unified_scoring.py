"""Run Day 41 against the latest Days 33-39 candidate output.

The current integrated SIM-501..505 dataset contains Day 37 HR interview scores,
but does not contain matching ATS or Day 26 screening scores. The script keeps
those fields null instead of inventing or joining unrelated candidate IDs.
"""
import csv
import json
from pathlib import Path
from unified_scoring.engine import UnifiedScoringEngine, load_unified_config

ROOT = Path(__file__).resolve().parent
source = ROOT / "outputs" / "five_candidate_full_results.json"
if not source.exists():
    raise SystemExit(f"Missing input file: {source}")

records = json.loads(source.read_text(encoding="utf-8"))
engine = UnifiedScoringEngine(load_unified_config(ROOT / "config" / "unified_scoring_weights.json"))
results = []
for record in records:
    candidate = record.get("candidate", {})
    hr = record.get("day37_hr_interview_report", {})
    hr_score = hr.get("overall_score")
    results.append(engine.calculate({
        "candidate_id": candidate.get("candidate_id"),
        "candidate_name": candidate.get("candidate_name"),
        "role": candidate.get("role", "unspecified"),
        "ats_score": None,
        "screening_score": None,
        "hr_interview_score": hr_score,
    }))

out = ROOT / "outputs"
out.mkdir(exist_ok=True)
(out / "day41_unified_candidate_scores.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
with (out / "day41_unified_candidate_scores.csv").open("w", newline="", encoding="utf-8") as handle:
    fields = ["candidate_id", "candidate_name", "role", "hiring_fit_percentage",
              "score_coverage_percent", "scoring_status", "missing_rounds"]
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    for item in results:
        row = {key: item.get(key) for key in fields}
        row["missing_rounds"] = ";".join(item["missing_rounds"])
        writer.writerow(row)

print(f"Candidates processed: {len(results)}")
print("ATS and screening scores: unavailable for these SIM candidate IDs; kept null.")
print("Results:")
for item in results:
    print(f"- {item['candidate_id']} {item.get('candidate_name')}: "
          f"HR={item['round_scores']['hr_interview_score']} | "
          f"fit={item['hiring_fit_percentage']} | coverage={item['score_coverage_percent']}% | "
          f"{item['scoring_status']}")
print(f"JSON and CSV saved in: {out}")
