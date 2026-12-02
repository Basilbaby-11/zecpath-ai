import json, sys, csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.simulation_engine import InterviewSimulationEngine
from src.accuracy_evaluator import evaluate_accuracy, by_candidate_type
from src.report_builder import build_report

engine=InterviewSimulationEngine(ROOT/"data/simulated_interview_sessions.json",ROOT/"config/simulation_config.json")
results=engine.run()
metrics=evaluate_accuracy(results)
groups=by_candidate_type(results)
report=build_report(results,metrics,groups)
out=ROOT/"outputs"; out.mkdir(exist_ok=True)
(out/"hr_interview_test_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
(out/"accuracy_evaluation.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
with (out/"session_comparison.csv").open("w",newline="",encoding="utf-8") as f:
    writer=csv.DictWriter(f,fieldnames=["session_id","candidate_id","candidate_type","ai_overall_score","manual_overall_score","overall_delta","absolute_error","scoring_inconsistency"])
    writer.writeheader()
    for r in results: writer.writerow({k:r[k] for k in writer.fieldnames})
print("SESSIONS:",len(results))
print("ACCURACY METRICS:",json.dumps(metrics,indent=2))
print("CANDIDATE TYPE COMPARISON:",json.dumps(groups,indent=2))
print("INCONSISTENCY FLAGS:",sum(r["scoring_inconsistency"] for r in results))
print("Outputs written to:",out)
