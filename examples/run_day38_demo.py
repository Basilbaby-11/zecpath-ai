import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.aptitude_engine import AptitudeEngine
from src.logical_reasoning_scorer import LogicalReasoningScorer
from src.scenario_evaluator import ScenarioEvaluator
engine=AptitudeEngine(ROOT/"data/aptitude_question_bank.json")
logical=LogicalReasoningScorer(ROOT/"config/aptitude_scoring_weights.json")
scenario=ScenarioEvaluator()
print("Selected questions:")
for q in engine.get_questions(4,seed=38): print(f"{q['id']}: {q['question']}")
lr=logical.score({"logical_correctness":4,"reasoning_process":4,"problem_solving_approach":3,"explanation_clarity":4}, "LOG-001")
sj=scenario.evaluate({"issue_identification":4,"prioritisation":4,"action_quality":5,"communication_and_escalation":4,"risk_awareness":4},"SJT-001")
report={"candidate_id":"SIM-DAY38-001","assessment_type":"illustrative_simulation","logical_reasoning":lr,"situational_judgement":sj,"overall_aptitude_score":round((lr["score"]+sj["score"])/2,2),"note":"Synthetic example; scores are illustrative reviewer inputs."}
out=ROOT/"outputs/sample_day38_report.json"; out.parent.mkdir(exist_ok=True); out.write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2)); print("Saved:",out)
