import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.simulation_engine import InterviewSimulationEngine
from src.accuracy_evaluator import evaluate_accuracy, by_candidate_type
from src.report_builder import build_report
class Day40Tests(unittest.TestCase):
 def setUp(self):
  self.engine=InterviewSimulationEngine(ROOT/"data/simulated_interview_sessions.json",ROOT/"config/simulation_config.json")
  self.results=self.engine.run()
 def test_all_eight_sessions_run(self): self.assertEqual(len(self.results),8)
 def test_all_four_candidate_types_covered(self):
  self.assertEqual({r["candidate_type"] for r in self.results},{"confident","hesitant","inexperienced","overqualified"})
 def test_scores_in_range(self):
  for r in self.results:
   self.assertTrue(0<=r["ai_overall_score"]<=100); self.assertTrue(0<=r["manual_overall_score"]<=100)
 def test_delta_calculation(self):
  r=self.results[0]; self.assertEqual(r["overall_delta"],round(r["ai_overall_score"]-r["manual_overall_score"],2))
 def test_accuracy_metrics(self):
  m=evaluate_accuracy(self.results); self.assertEqual(m["sessions_evaluated"],8); self.assertGreaterEqual(m["mean_absolute_error"],0)
 def test_candidate_type_metrics(self): self.assertEqual(len(by_candidate_type(self.results)),4)
 def test_inconsistency_threshold(self):
  for r in self.results: self.assertEqual(r["scoring_inconsistency"],abs(r["overall_delta"])>=5)
 def test_report_has_recommendations(self):
  m=evaluate_accuracy(self.results); report=build_report(self.results,m,by_candidate_type(self.results))
  self.assertTrue(report["improvement_recommendations"]); self.assertEqual(len(report["session_results"]),8)
if __name__=="__main__": unittest.main()
