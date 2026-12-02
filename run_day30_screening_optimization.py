"""Run Day 30 benchmark, human-label comparison and real-sample smoke test."""
import argparse, json
from screening_optimization.evaluator import run_day30_evaluation

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--benchmark",default="data/day30_human_labeled_benchmark.json")
    p.add_argument("--day25",default="reports/DAY25_REAL_AUDIO_TEST_OUTPUT.json")
    p.add_argument("--day26",default="reports/DAY26_SCREENING_SCORE_OUTPUT.json")
    p.add_argument("--day27",default="reports/DAY27_BEHAVIORAL_INDICATORS_REPORT.json")
    p.add_argument("--output",default="reports/DAY30_SCREENING_SYSTEM_TEST_REPORT.json")
    p.add_argument("--review-threshold",type=float,default=65.0)
    a=p.parse_args()
    report=run_day30_evaluation(a.benchmark,a.day25,a.day26,a.day27,a.output,
                                review_threshold=a.review_threshold)
    print(json.dumps({
      "benchmark_scenarios":report["benchmark"]["intent_detection"]["scenario_count"],
      "target_intent_inclusion_accuracy":report["benchmark"]["intent_detection"]["target_intent_inclusion_accuracy"],
      "intent_macro_f1":report["benchmark"]["intent_detection"]["macro_f1"],
      "human_vs_ai_route_agreement":report["benchmark"]["human_vs_ai_route_comparison"]["route_agreement"],
      "real_sample_overall_score":report["real_sample_smoke_test"]["day26_overall_score"],
      "real_sample_optimized_routes":report["real_sample_smoke_test"]["optimized_question_routes"],
      "report":a.output
    },indent=2))
if __name__=="__main__": main()
