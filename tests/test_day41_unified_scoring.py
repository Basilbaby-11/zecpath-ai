import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from unified_scoring.engine import UnifiedScoringEngine, load_unified_config

class Day41UnifiedScoringTests(unittest.TestCase):
    def setUp(self):
        self.engine = UnifiedScoringEngine(load_unified_config(ROOT / "config" / "unified_scoring_weights.json"))

    def test_full_score_weighted_correctly(self):
        result = self.engine.calculate({
            "candidate_id": "T-1", "role": "Junior AI Engineer",
            "ats_score": 80, "screening_score": 70, "hr_interview_score": 90
        })
        self.assertEqual(result["hiring_fit_percentage"], 80.5)
        self.assertEqual(result["scoring_status"], "READY_FOR_RECRUITER_REVIEW")
        self.assertEqual(result["score_coverage"], 1.0)

    def test_role_specific_weights_applied(self):
        result = self.engine.calculate({
            "candidate_id": "T-2", "role": "Python Developer",
            "ats_score": 80, "screening_score": 70, "hr_interview_score": 90
        })
        self.assertEqual(result["configured_weights"], {
            "ats_score": 0.4, "screening_score": 0.25, "hr_interview_score": 0.35
        })
        self.assertEqual(result["hiring_fit_percentage"], 81.0)

    def test_missing_score_is_not_zero(self):
        result = self.engine.calculate({
            "candidate_id": "T-3", "role": "Junior AI Engineer",
            "ats_score": 80, "screening_score": None, "hr_interview_score": 90
        })
        self.assertAlmostEqual(result["hiring_fit_percentage"], 85.0)
        self.assertEqual(result["score_coverage"], 0.7)
        self.assertEqual(result["missing_rounds"], ["screening_score"])

    def test_low_coverage_blocks_ready_status(self):
        result = self.engine.calculate({
            "candidate_id": "T-4", "role": "Junior AI Engineer",
            "ats_score": None, "screening_score": None, "hr_interview_score": 90
        })
        self.assertEqual(result["scoring_status"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(result["score_coverage"], 0.35)

    def test_invalid_score_rejected(self):
        with self.assertRaises(ValueError):
            self.engine.calculate({"candidate_id": "T-5", "ats_score": 101})

    def test_five_candidate_end_to_end_fixture(self):
        # Synthetic unit-test fixture only; these values are NOT production candidate records.
        fixture = [
            ("SIM-501", 80, 85, 86.39),
            ("SIM-502", 65, 68, 69.18),
            ("SIM-503", 78, 80, 78.51),
            ("SIM-504", 92, 90, 85.06),
            ("SIM-505", 72, 70, 75.25),
        ]
        results = [self.engine.calculate({
            "candidate_id": cid, "role": "Junior AI Engineer",
            "ats_score": ats, "screening_score": screening, "hr_interview_score": hr
        }) for cid, ats, screening, hr in fixture]
        self.assertEqual(len(results), 5)
        self.assertTrue(all(r["scoring_status"] == "READY_FOR_RECRUITER_REVIEW" for r in results))
        self.assertTrue(all(0 <= r["hiring_fit_percentage"] <= 100 for r in results))
        self.assertEqual(len({r["candidate_id"] for r in results}), 5)

if __name__ == "__main__":
    unittest.main()
