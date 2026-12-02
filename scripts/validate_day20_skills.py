
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_DIR = ROOT / "data" / "day20_demo" / "expected_results"
RESULTS_FILE = ROOT / "data" / "day20_demo" / "demo_run_results.json"

# Normalize equivalent skill names
ALIASES = {
    "nlp": "natural language processing",
    "ml": "machine learning",
    "sklearn": "scikit-learn",
    "express.js": "express",
}

def normalize(skill):
    skill = skill.strip().lower()
    return ALIASES.get(skill, skill)

with open(RESULTS_FILE, encoding="utf-8") as file:
    results = json.load(file)

actual = {
    candidate["candidate_id"]: set(
        normalize(skill)
        for skill in candidate["job_results"][0]["detected_skills"]
    )
    for candidate in results["candidates"]
}

total_expected = 0
total_detected = 0
total_matched = 0

print("\nDAY 20 SKILL EXTRACTION VALIDATION")
print("=" * 85)
print(f"{'Candidate':<12} {'Expected':<12} {'Detected':<12} {'Matched':<12} Missing")
print("-" * 85)

for file_path in sorted(EXPECTED_DIR.glob("*.json")):
    with open(file_path, encoding="utf-8") as file:
        expected = json.load(file)

    candidate_id = expected["candidate_id"]
    expected_skills = {
        normalize(skill) for skill in expected["skills"]
    }
    detected_skills = actual.get(candidate_id, set())

    matched = expected_skills & detected_skills
    missing = expected_skills - detected_skills

    total_expected += len(expected_skills)
    total_detected += len(detected_skills)
    total_matched += len(matched)

    print(
        f"{candidate_id:<12} "
        f"{len(expected_skills):<12} "
        f"{len(detected_skills):<12} "
        f"{len(matched):<12} "
        f"{sorted(missing)}"
    )

precision = total_matched / total_detected if total_detected else 0
recall = total_matched / total_expected if total_expected else 0
f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print("\nAGGREGATE RESULTS")
print("=" * 40)
print(f"Expected skills: {total_expected}")
print(f"Detected skills: {total_detected}")
print(f"Correct matches: {total_matched}")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")
