import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_day41_cross_round_integration import build


class Day41CrossRoundIntegrationTests(unittest.TestCase):
    def test_only_exact_candidate_ids_are_joined(self):
        results, audit = build(ROOT)
        self.assertEqual(len(audit["records"]["hr_candidate_ids"]), 5)
        self.assertEqual(len(audit["records"]["screening_candidate_ids"]), 6)
        self.assertEqual(audit["matching"]["hr_and_screening"], [])
        self.assertEqual(audit["matching"]["all_three_rounds"], [])
        self.assertEqual(len(results), 11)

    def test_no_ats_scores_are_fabricated(self):
        results, audit = build(ROOT)
        self.assertEqual(len(audit["records"]["ats_candidate_ids"]), 10)
        self.assertEqual(audit["records"]["ats_joined_candidate_ids"], [])
        self.assertTrue(all(item["round_scores"]["ats_score"] is None for item in results))

    def test_hr_and_screening_records_remain_separate(self):
        results, _ = build(ROOT)
        by_id = {item["candidate_id"]: item for item in results}
        self.assertIsNotNone(by_id["SIM-501"]["round_scores"]["hr_interview_score"])
        self.assertIsNone(by_id["SIM-501"]["round_scores"]["screening_score"])
        self.assertIsNotNone(by_id["candidate_01_strong"]["round_scores"]["screening_score"])
        self.assertIsNone(by_id["candidate_01_strong"]["round_scores"]["hr_interview_score"] )
        imported = by_id["CANDIDATE_TEST_001"]
        self.assertEqual(imported["round_scores"]["screening_score"], 86.38)
        self.assertIsNone(imported["round_scores"]["ats_score"])
        self.assertIsNone(imported["round_scores"]["hr_interview_score"])
        self.assertEqual(imported["scoring_status"], "INSUFFICIENT_EVIDENCE")


if __name__ == "__main__":
    unittest.main()
