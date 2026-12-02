"""Day 30 validation for the five actual Day 24-29 candidate integrations.
Uses the existing curated 20-scenario Day 30 benchmark and routes each candidate's
question-level scores conservatively. It does not auto-reject candidates.
"""
import json
from pathlib import Path
from screening_optimization.evaluator import evaluate_benchmark, optimize_triage
from intent_engine.answer_understanding import AnswerUnderstandingEngine

ROOT=Path(__file__).resolve().parent
INPUT=ROOT/"reports"/"FIVE_CANDIDATE_AUDIO_RESULTS.json"
CANDIDATE_ROOT=ROOT/"reports"/"five_candidate_integration"
BENCHMARK=ROOT/"data"/"day30_human_labeled_benchmark.json"
OUT=CANDIDATE_ROOT/"day30_validation"
OUT.mkdir(parents=True,exist_ok=True)
THRESHOLD=65.0

def main():
    benchmark=json.loads(BENCHMARK.read_text(encoding="utf-8"))
    engine=AnswerUnderstandingEngine(semantic=False)
    metrics=evaluate_benchmark(benchmark["scenarios"],engine)
    candidate_rows=[]
    for folder in sorted(CANDIDATE_ROOT.iterdir()):
        if not folder.is_dir() or folder.name=="day30_validation":
            continue
        p25=folder/"day25_answer_understanding.json"
        p26=folder/"day26_screening_score.json"
        p29=folder/"day29_conversation_state.json"
        if not (p25.exists() and p26.exists() and p29.exists()):
            candidate_rows.append({"candidate_id":folder.name,"status":"INCOMPLETE_INPUTS"})
            continue
        answers=json.loads(p25.read_text(encoding="utf-8"))
        scores=json.loads(p26.read_text(encoding="utf-8"))
        state=json.loads(p29.read_text(encoding="utf-8"))
        score_by_id={x.get("question_id"):x for x in scores.get("question_scores",[])}
        routes=[]
        for ans in answers:
            understanding=ans.get("understanding_result") or {}
            score=score_by_id.get(ans.get("question_id"),{"question_id":ans.get("question_id"),"status":"unscorable","score":None})
            triage=optimize_triage(score,understanding,review_threshold=THRESHOLD)
            routes.append({"question_id":ans.get("question_id"),"score":score.get("score"),
                           "score_status":score.get("status"),**triage})
        candidate_report={"candidate_id":folder.name,"day30_status":"COMPLETED",
            "day25_answer_count":len(answers),"day26_overall_score":scores.get("screening_score"),
            "day26_status":scores.get("status"),"day29_state":state.get("state"),
            "question_routes":routes,"automatic_rejection":False,
            "human_decision_required":True,
            "note":"Offline validation only. Routes are question-level triage suggestions, not candidate selection decisions."}
        (folder/"day30_optimization_validation.json").write_text(json.dumps(candidate_report,indent=2,ensure_ascii=False),encoding="utf-8")
        candidate_rows.append({"candidate_id":folder.name,"status":"COMPLETED",
            "day25_answer_count":len(answers),"day26_overall_score":scores.get("screening_score"),
            "day26_status":scores.get("status"),"day29_state":state.get("state"),
            "question_route_counts":{r:sum(x["route"]==r for x in routes) for r in ["RECRUITER_REVIEW","FOLLOW_UP","HUMAN_REVIEW"]},
            "automatic_rejection":False,"human_decision_required":True})
    sim_path=ROOT/"reports"/"DAY30_SIMULATED_CALL_RESULTS.json"
    sim_summary=None
    if sim_path.exists():
        sim_summary=json.loads(sim_path.read_text(encoding="utf-8")).get("summary")
    report={"report_title":"Day 30 – Five Candidate Screening Validation & Optimization",
      "scope":"Five supplied synthetic candidate audio transcripts integrated through Days 24-29, plus the existing 20-scenario curated synthetic benchmark.",
      "benchmark":{"dataset":benchmark.get("dataset_name"),"labeling_note":benchmark.get("labeling_note"),
        "scenario_count":metrics["scenario_count"],"target_intent_inclusion_accuracy":metrics["target_intent_inclusion_accuracy"],
        "primary_intent_accuracy":metrics["primary_intent_accuracy"],"macro_f1":metrics["macro_f1"],
        "per_intent_metrics":metrics["per_intent_metrics"],"confusion_matrix":metrics["confusion_matrix"]},
      "optimization":{"review_threshold":THRESHOLD,"automatic_rejections":0,
        "policy":"Low/unknown/incomplete evidence routes to human review or follow-up; all final hiring decisions remain with a recruiter."},
      "simulated_call_tests":sim_summary or {"status":"not_run","note":"Run python run_day30_simulated_calls.py to generate two deterministic call simulations."},
      "five_candidate_results":candidate_rows,
      "limitations":["The five recordings are synthetic examples, not real applicant evidence.",
        "The 20 benchmark scenarios use curated illustrative labels, not independent expert annotations.",
        "Five candidate samples are too small to establish production accuracy, fairness, or generalization.",
        "Question segmentation and matching require human verification; scoring outputs are provisional.",
        "Conversation state is replayed offline; no real-time or concurrent voice calls are tested.",
        "Communication signals such as pace, pauses, filler words or sentiment must not be used as hiring criteria."],
      "next_steps":["Manually verify question-to-answer mapping for all five candidates.",
        "Calibrate AI Engineer scoring rubrics against job-related criteria and multiple human reviewers.",
        "Run larger consented, representative tests across languages and audio conditions.",
        "Perform a separate concurrency/load test before claiming simultaneous candidate support."]}
    (OUT/"DAY30_FIVE_CANDIDATE_VALIDATION_REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    (OUT/"DAY30_FIVE_CANDIDATE_VALIDATION_REPORT.md").write_text(render_md(report),encoding="utf-8")
    print(json.dumps({"benchmark_scenarios":metrics["scenario_count"],"target_intent_inclusion_accuracy":metrics["target_intent_inclusion_accuracy"],
      "primary_intent_accuracy":metrics["primary_intent_accuracy"],"macro_f1":metrics["macro_f1"],
      "candidate_count":sum(x.get("status")=="COMPLETED" for x in candidate_rows),
      "report":str(OUT/"DAY30_FIVE_CANDIDATE_VALIDATION_REPORT.json")},indent=2))

def render_md(r):
    b=r["benchmark"]
    lines=["# Day 30 – Five Candidate Screening Validation & Optimization","",
      "## Benchmark results",f"- Scenarios: {b['scenario_count']}",
      f"- Target intent inclusion accuracy: {b['target_intent_inclusion_accuracy']:.2%}",
      f"- Primary intent accuracy: {b['primary_intent_accuracy']:.2%}",f"- Macro F1: {b['macro_f1']:.4f}","",
      "## Five-candidate integration", "| Candidate | Status | Answers | Day 26 score | Day 29 state |","|---|---:|---:|---:|---|"]
    for x in r["five_candidate_results"]:
        lines.append(f"| {x['candidate_id']} | {x['status']} | {x.get('day25_answer_count','—')} | {x.get('day26_overall_score','—')} | {x.get('day29_state','—')} |")
    lines += ["","## Safety and limitations", "- Automatic rejection is disabled; recruiter decision is required."]
    lines += [f"- {x}" for x in r["limitations"]]
    lines += ["","## Recommended next steps"]+[f"- {x}" for x in r["next_steps"]]
    return "\n".join(lines)+"\n"
if __name__=="__main__": main()
