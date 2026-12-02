
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DIR = ROOT / "data/day20_demo/expected_results"
RESULTS_FILE = ROOT / "data/day20_demo/demo_run_results.json"

ALIASES = {
    "nlp": "natural language processing",
    "ml": "machine learning",
    "sklearn": "scikit-learn",
}

def normalize(skill):
    skill = skill.strip().lower()
    return ALIASES.get(skill, skill)

results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))

for candidate in results["candidates"]:
    cid = candidate["candidate_id"]
    expected_file = EXPECTED_DIR / f"{cid}.json"

    expected_data = json.loads(
        expected_file.read_text(encoding="utf-8")
    )

    expected = {normalize(s) for s in expected_data["skills"]}
    detected = {
        normalize(s)
        for s in candidate["job_results"][0]["detected_skills"]
    }

    missing = expected - detected
    extra = detected - expected

    if missing or extra:
        print(f"\n{cid}")
        print("Missing skills:", sorted(missing))
        print("Unexpected skills:", sorted(extra))
