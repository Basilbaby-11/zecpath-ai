import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.integrated_pipeline import IntegratedInterviewPipeline
class IntegratedPipelineTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.pipeline=IntegratedInterviewPipeline(ROOT)
  cls.session=json.loads((ROOT/"data/sample_integrated_interview.json").read_text(encoding="utf-8"))
  cls.result=cls.pipeline.process(cls.session)
 def test_processes_day33_question_bank(self):
  self.assertGreater(self.result["processed_question_count"],0)
  self.assertTrue(self.result["selected_questions"])
 def test_day34_followups_returned(self):
  self.assertEqual(len(self.result["day34_follow_up_decisions"]),self.result["processed_question_count"])
 def test_day35_communication_scores_present(self):
  self.assertIn("overall_score",self.result["question_results"][0]["communication"])
 def test_day36_behavioral_signals_present(self):
  self.assertIn("hesitation_markers",self.result["question_results"][0]["behavioral_signals"])
 def test_day37_hr_score_present(self):
  self.assertIsNotNone(self.result["day37_hr_interview_report"]["overall_score"])
 def test_day38_aptitude_scores_present(self):
  self.assertIsNotNone(self.result["day38_aptitude"]["overall_aptitude_score"])
 def test_day39_recruiter_summary_present(self):
  self.assertIn("natural_language_summary",self.result["day39_recruiter_summary"])
  self.assertTrue(self.result["day39_recruiter_markdown"].startswith("# Interview Summary"))
 def test_human_review_flag(self):
  self.assertTrue(self.result["human_review_required"])
 def test_missing_candidate_rejected(self):
  bad={"candidate":{},"responses":[{}]}
  with self.assertRaises(ValueError): self.pipeline.process(bad)
if __name__=="__main__": unittest.main()
