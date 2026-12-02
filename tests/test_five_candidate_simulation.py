import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.integrated_pipeline import IntegratedInterviewPipeline
class FiveCandidateTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.sessions=json.loads((ROOT/"data/five_candidate_interviews.json").read_text(encoding="utf-8"))
  cls.pipeline=IntegratedInterviewPipeline(ROOT)
  cls.results=[cls.pipeline.process(s) for s in cls.sessions]
 def test_five_distinct_candidates(self): self.assertEqual(len(self.results),5); self.assertEqual(len({r["candidate"]["candidate_id"] for r in self.results}),5)
 def test_each_candidate_processes_five_questions(self):
  self.assertTrue(all(r["processed_question_count"]==5 for r in self.results))
 def test_each_candidate_has_day37_score(self): self.assertTrue(all(r["day37_hr_interview_report"]["overall_score"] is not None for r in self.results))
 def test_each_candidate_has_day38_aptitude(self): self.assertTrue(all(r["day38_aptitude"]["overall_aptitude_score"] is not None for r in self.results))
 def test_each_candidate_has_day39_summary(self): self.assertTrue(all(r["day39_recruiter_summary"]["overall_hr_performance"]["score"] is not None for r in self.results))
 def test_all_reports_require_human_review(self): self.assertTrue(all(r["human_review_required"] for r in self.results))
 def test_expected_profile_types(self): self.assertEqual({s["candidate_profile_type"] for s in self.sessions},{"confident","hesitant","inexperienced","overqualified","mixed_evidence"})
if __name__=="__main__": unittest.main()
