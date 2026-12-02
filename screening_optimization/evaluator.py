"""Day 30: human-labelled benchmark evaluation and conservative screening triage."""
from __future__ import annotations
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from intent_engine.answer_understanding import AnswerUnderstandingEngine
from screening_scoring.scoring_engine import ScreeningScoringEngine

ROUTES=("RECRUITER_REVIEW","FOLLOW_UP","HUMAN_REVIEW")

def _prf(tp:int,fp:int,fn:int):
    precision=tp/(tp+fp) if tp+fp else 0.0
    recall=tp/(tp+fn) if tp+fn else 0.0
    f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
    return {"precision":round(precision,4),"recall":round(recall,4),"f1":round(f1,4)}

def evaluate_benchmark(scenarios: List[Dict[str,Any]], engine: Optional[AnswerUnderstandingEngine]=None):
    """Compare predicted intents/routes with the benchmark's human-authored labels."""
    engine=engine or AnswerUnderstandingEngine(semantic=False)
    labels=sorted({str(s["human_intent"]) for s in scenarios})
    confusion={actual:{pred:0 for pred in labels} for actual in labels}
    rows=[]
    correct=0
    for s in scenarios:
        result=engine.understand(str(s.get("answer","")),str(s.get("question","")))
        predicted=result.get("intents") or ["unknown"]
        # Multi-intent answers are correct if the human-labelled target is among predictions.
        expected=s["human_intent"]
        hit=expected in predicted
        correct+=int(hit)
        # For a conventional confusion matrix, use first predicted intent; retain all intents in row detail.
        primary=predicted[0] if predicted else "unknown"
        if primary not in labels:
            labels.append(primary)
            for row in confusion.values(): row[primary]=0
            confusion[primary]={x:0 for x in labels}
        confusion.setdefault(expected,{x:0 for x in labels})
        for row in confusion.values():
            for label in labels: row.setdefault(label,0)
        confusion[expected][primary]+=1
        rows.append({"scenario_id":s["id"],"human_intent":expected,"ai_intents":predicted,
                     "intent_match":hit,"human_route":s.get("human_route"),
                     "understanding_complete":result.get("is_complete"),
                     "missing_fields":result.get("missing_fields",[]),
                     "is_off_topic":result.get("is_off_topic",False)})
    accuracy=correct/len(scenarios) if scenarios else 0.0
    primary_correct=sum(1 for row in rows if (row["ai_intents"][0] if row["ai_intents"] else "unknown")==row["human_intent"])
    primary_accuracy=primary_correct/len(scenarios) if scenarios else 0.0
    per_class={}
    for label in labels:
        tp=confusion.get(label,{}).get(label,0)
        fp=sum(confusion.get(actual,{}).get(label,0) for actual in labels if actual!=label)
        fn=sum(confusion.get(label,{}).get(pred,0) for pred in labels if pred!=label)
        per_class[label]=_prf(tp,fp,fn)
    macro_f1=sum(x["f1"] for x in per_class.values())/len(per_class) if per_class else 0.0
    return {"scenario_count":len(scenarios),"target_intent_inclusion_accuracy":round(accuracy,4),
            "primary_intent_accuracy":round(primary_accuracy,4),
            "macro_f1":round(macro_f1,4),"confusion_matrix":confusion,
            "per_intent_metrics":per_class,"scenario_results":rows}

def optimize_triage(score_result: Dict[str,Any], understanding: Dict[str,Any], *,
                    review_threshold: float=65.0) -> Dict[str,Any]:
    """Conservative route policy: never auto-reject; missing evidence goes to follow-up/review."""
    score=score_result.get("score")
    if score_result.get("status") in {"unanswered","unscorable","needs_review"} or not score_result.get("question_id"):
        route="FOLLOW_UP"
        reason="No eligible scored answer; request clarification or recruiter follow-up."
    elif not (understanding.get("intents") or []) or understanding.get("intents")==["unknown"] or understanding.get("is_off_topic"):
        route="HUMAN_REVIEW"
        reason="Intent is unknown or response may be off-topic; human context review required."
    elif understanding.get("is_complete") is False or understanding.get("missing_fields"):
        route="FOLLOW_UP"
        reason="Required information is missing or answer completeness is not confirmed."
    elif score is None:
        route="FOLLOW_UP"
        reason="No reliable score is available; obtain more information."
    elif float(score)<float(review_threshold):
        route="HUMAN_REVIEW"
        reason=f"Score is below the {review_threshold:g} review threshold; do not reject automatically."
    else:
        route="RECRUITER_REVIEW"
        reason=f"Score meets the {review_threshold:g} threshold; recruiter review is still required."
    return {"route":route,"reason":reason,"score":score,"review_threshold":float(review_threshold),
            "automatic_rejection":False,"human_decision_required":True}

def _route_metrics(rows):
    labels=list(ROUTES)
    matrix={x:{y:0 for y in labels} for x in labels}
    matches=0
    for row in rows:
        actual=row["human_route"]; predicted=row["ai_route"]
        if actual not in matrix: matrix[actual]={y:0 for y in labels}
        if predicted not in matrix[actual]: 
            for r in matrix.values(): r[predicted]=0
        matrix[actual][predicted]+=1
        matches+=int(actual==predicted)
    return {"route_agreement":round(matches/len(rows),4) if rows else 0.0,
            "route_confusion_matrix":matrix}

def run_day30_evaluation(benchmark_path: str, real_day25_path: str, real_day26_path: str,
                         real_day27_path: str, output_path: str, *,
                         review_threshold: float=65.0):
    benchmark=json.loads(Path(benchmark_path).read_text(encoding="utf-8"))
    scenarios=benchmark["scenarios"]
    understanding_engine=AnswerUnderstandingEngine(semantic=False)
    scoring_engine=ScreeningScoringEngine()
    intent_metrics=evaluate_benchmark(scenarios,understanding_engine)

    # Human-labelled route comparison on the curated benchmark.
    route_rows=[]
    for s in scenarios:
        understanding=understanding_engine.understand(s["answer"],s["question"])
        record={"question":s["question"],"question_id":s["id"],"status":"success",
                "stt_result":{"text":s["answer"]},"understanding_result":understanding}
        score=scoring_engine.score_question(record)
        route=optimize_triage(score,understanding,review_threshold=review_threshold)
        route_rows.append({"scenario_id":s["id"],"human_route":s["human_route"],"ai_route":route["route"],
                           "route_match":s["human_route"]==route["route"],"score":route["score"],
                           "reason":route["reason"]})
    route_summary=_route_metrics(route_rows)
    threshold_sweep=[]
    for threshold in (55.0,65.0,75.0,85.0):
        counts=Counter()
        for s in scenarios:
            u=understanding_engine.understand(s["answer"],s["question"])
            rec={"question":s["question"],"question_id":s["id"],"status":"success",
                 "stt_result":{"text":s["answer"]},"understanding_result":u}
            scored=scoring_engine.score_question(rec)
            counts[optimize_triage(scored,u,review_threshold=threshold)["route"]]+=1
        threshold_sweep.append({"review_threshold":threshold,
                                "route_counts":{k:counts.get(k,0) for k in ROUTES},
                                "automatic_rejections":0})

    # Actual user-provided pipeline outputs: summarize observed system behavior, do not relabel as human ground truth.
    day25=json.loads(Path(real_day25_path).read_text(encoding="utf-8"))
    day26=json.loads(Path(real_day26_path).read_text(encoding="utf-8"))
    day27=json.loads(Path(real_day27_path).read_text(encoding="utf-8"))
    actual_routes=[]
    for record,score in zip(day25,day26.get("question_scores",[])):
        understanding=record.get("understanding_result") or {}
        route=optimize_triage(score,understanding,review_threshold=review_threshold)
        actual_routes.append({"question_id":score.get("question_id"),"score":score.get("score"),
                              "route":route["route"],"reason":route["reason"]})
    scores=[x.get("score") for x in day26.get("question_scores",[]) if isinstance(x.get("score"),(int,float))]
    sim_path=Path(output_path).with_name("DAY30_SIMULATED_CALL_RESULTS.json")
    simulated_calls=json.loads(sim_path.read_text(encoding="utf-8")) if sim_path.exists() else None
    report={
      "report_title":"Day 30 – Screening System Testing & Optimization Report",
      "report_version":"1.0",
      "evaluation_scope":"Curated human-labelled synthetic benchmark plus a smoke-test analysis of the supplied Day 25–27 sample session.",
      "benchmark":{"name":benchmark.get("dataset_name"),"labeling_note":benchmark.get("labeling_note"),
                   "intent_detection":intent_metrics,"human_vs_ai_route_comparison":route_summary,
                   "route_comparison_rows":route_rows},
      "optimization":{"intent_classifier":"Expanded technology, employment, availability and salary vocabulary; removed generic bare 'expect' salary trigger to reduce unrelated salary false positives.",
                      "scoring_threshold":review_threshold,
                      "threshold_sweep":threshold_sweep,
                      "automatic_rejections":0,
                      "false_rejection_rate":"Not applicable: the system does not issue automatic rejection decisions.",
                      "false_rejection_safeguard":"Automatic rejection is disabled. Low scores, unknown intents and missing information route to human review or follow-up.",
                      "conversation_logic":"Retains bounded retries, polite rephrasing, duplicate-answer handling, candidate-requested human handoff and safe technical-error termination."},
      "simulated_calls":simulated_calls.get("summary") if simulated_calls else {
          "status":"not_run","instruction":"Run python run_day30_simulated_calls.py to generate call simulation evidence."},
      "real_sample_smoke_test":{"day25_answers":len(day25),"day26_overall_score":day26.get("screening_score"),
                                "day26_status":day26.get("status"),"scored_question_count":day26.get("scored_question_count"),
                                "mean_question_score":round(sum(scores)/len(scores),2) if scores else None,
                                "day27_average_speaking_rate_wpm":day27.get("communication_metrics",{}).get("average_speaking_rate_wpm"),
                                "day27_sentiment_summary":day27.get("sentiment_summary"),
                                "optimized_question_routes":actual_routes},
      "limitations":["The human labels are curated illustrative test labels, not independent expert annotations.",
                     "The benchmark contains only 20 scenarios and cannot establish production accuracy or fairness.",
                     "The supplied real sample contains only three answers and is a smoke test, not a representative validation cohort.",
                     "No automatic candidate rejection is performed; a recruiter must make the hiring decision.",
                     "Sentiment, pauses, filler words and speaking pace are descriptive only and must not determine hiring outcomes."],
      "recommendations":["Collect a larger consented, representative dataset with two independent human annotators.",
                         "Report per-intent precision, recall and F1 by role and language before production.",
                         "Calibrate score thresholds on job-related criteria and monitor false-rejection rates.",
                         "Keep unknown, incomplete and low-confidence responses in human review rather than rejection."]
    }
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    Path(output_path).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    return report
