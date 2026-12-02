import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.interview_summary_generator import InterviewSummaryGenerator
from src.report_renderer import render_markdown
class Day39Tests(unittest.TestCase):
 def setUp(self):
  self.gen=InterviewSummaryGenerator(ROOT/"config/interview_summary_config.json")
  self.data=json.loads((ROOT/"data/sample_interview_analysis.json").read_text(encoding="utf-8"))
 def test_generates_candidate_summary(self):
  r=self.gen.generate(self.data); self.assertEqual(r["candidate"]["candidate_id"],"SIM-039-001")
 def test_weighted_score(self):
  r=self.gen.generate(self.data); self.assertEqual(r["overall_hr_performance"]["score"],81.25)
 def test_missing_scores_renormalised(self):
  d=dict(self.data); d["aptitude"]={}
  r=self.gen.generate(d); self.assertEqual(r["overall_hr_performance"]["score"],81.5); self.assertAlmostEqual(r["overall_hr_performance"]["score_coverage"],1/3,places=2)
 def test_inconsistency_highlighted(self):
  r=self.gen.generate(self.data); self.assertEqual(len(r["inconsistencies"]),1); self.assertTrue(any("inconsistency" in x.lower() for x in r["risk_flags"]))
 def test_missing_candidate_id_rejected(self):
  d=dict(self.data); d["candidate"]={"candidate_name":"No ID"}
  with self.assertRaises(ValueError): self.gen.generate(d)
 def test_out_of_range_score_rejected(self):
  d=json.loads(json.dumps(self.data)); d["hr_interview"]["overall_score"]=120
  with self.assertRaises(ValueError): self.gen.generate(d)
 def test_markdown_render(self):
  r=self.gen.generate(self.data); md=render_markdown(r); self.assertIn("Overall HR performance",md); self.assertIn("Natural-language summary",md)
 def test_missing_score_not_zero(self):
  d=json.loads(json.dumps(self.data)); d["hr_interview"]={}; d["aptitude"]={}
  r=self.gen.generate(d); self.assertIsNone(r["overall_hr_performance"]["score"]); self.assertEqual(r["overall_hr_performance"]["interpretation"],"INSUFFICIENT_DATA")
if __name__=="__main__": unittest.main()
