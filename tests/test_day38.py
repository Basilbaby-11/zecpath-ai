import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.aptitude_engine import AptitudeEngine
from src.logical_reasoning_scorer import LogicalReasoningScorer
from src.scenario_evaluator import ScenarioEvaluator
class Day38Tests(unittest.TestCase):
 def setUp(self):
  self.engine=AptitudeEngine(ROOT/"data/aptitude_question_bank.json")
  self.logical=LogicalReasoningScorer(ROOT/"config/aptitude_scoring_weights.json")
  self.scenario=ScenarioEvaluator()
 def test_bank_unique_ids(self):
  ids=[q["id"] for q in self.engine.bank]; self.assertEqual(len(ids),len(set(ids))); self.assertGreaterEqual(len(ids),8)
 def test_filter(self):
  qs=self.engine.get_questions(10,question_type="logical_reasoning"); self.assertEqual(len(qs),4)
 def test_seed_reproducibility(self):
  self.assertEqual(self.engine.get_questions(3,seed=12),self.engine.get_questions(3,seed=12))
 def test_perfect_logical_score(self):
  r=self.logical.score({k:5 for k in self.logical.weights}); self.assertEqual(r["score"],100.0)
 def test_missing_dimension_renormalised(self):
  r=self.logical.score({"logical_correctness":4}); self.assertEqual(r["score"],80.0); self.assertEqual(r["coverage"],.25)
 def test_invalid_rating_rejected(self):
  with self.assertRaises(ValueError): self.logical.score({"logical_correctness":6})
 def test_perfect_scenario_score(self):
  r=self.scenario.evaluate({k:5 for k in self.scenario.weights},"SJT-001"); self.assertEqual(r["score"],100.0)
 def test_empty_scenario_rejected(self):
  with self.assertRaises(ValueError): self.scenario.evaluate({})
if __name__=="__main__": unittest.main()
