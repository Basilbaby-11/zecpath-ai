import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.integrated_pipeline import IntegratedInterviewPipeline
session=json.loads((ROOT/"data/sample_integrated_interview.json").read_text(encoding="utf-8"))
pipeline=IntegratedInterviewPipeline(ROOT)
result=pipeline.process(session)
out=ROOT/"outputs"; out.mkdir(exist_ok=True)
(out/"integrated_interview_result.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
(out/"recruiter_summary.md").write_text(result["day39_recruiter_markdown"],encoding="utf-8")
print("Candidate:",result["candidate"]["candidate_id"])
print("Questions processed:",result["processed_question_count"])
print("Day 37 HR score:",result["day37_hr_interview_report"]["overall_score"])
print("Day 38 aptitude:",result["day38_aptitude"]["overall_aptitude_score"])
print("Day 39 summary score:",result["day39_recruiter_summary"]["overall_hr_performance"]["score"])
print("Human review required:",result["human_review_required"])
print("Saved JSON and Markdown to outputs/")
