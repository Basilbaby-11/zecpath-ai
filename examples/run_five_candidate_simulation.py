import json, csv, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.integrated_pipeline import IntegratedInterviewPipeline
sessions=json.loads((ROOT/"data/five_candidate_interviews.json").read_text(encoding="utf-8"))
pipeline=IntegratedInterviewPipeline(ROOT)
results=[]
for session in sessions:
    result=pipeline.process(session)
    results.append(result)
out=ROOT/"outputs"; out.mkdir(exist_ok=True)
(out/"five_candidate_full_results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
rows=[]
for r in results:
    s=r["day39_recruiter_summary"]["overall_hr_performance"]
    rows.append({
      "candidate_id":r["candidate"]["candidate_id"],
      "candidate_name":r["candidate"]["candidate_name"],
      "profile_type":next(x["candidate_profile_type"] for x in sessions if x["candidate"]["candidate_id"]==r["candidate"]["candidate_id"]),
      "questions_processed":r["processed_question_count"],
      "day37_hr_score":r["day37_hr_interview_report"]["overall_score"],
      "day38_logical_score":r["day38_aptitude"]["logical_reasoning"]["score"],
      "day38_situational_score":r["day38_aptitude"]["situational_judgement"]["score"],
      "day38_aptitude_overall":r["day38_aptitude"]["overall_aptitude_score"],
      "day39_summary_score":s["score"],
      "followups_suggested":sum(1 for x in r["day34_follow_up_decisions"] if x["decision"]["eligible"]),
      "contradiction_flags":sum(len(x["behavioral_signals"]["contradiction_flags"]) for x in r["question_results"]),
      "human_review_required":r["human_review_required"]
    })
with (out/"five_candidate_comparison.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
(out/"five_candidate_comparison.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
print(json.dumps(rows,indent=2))
