
import json
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
RESUME_DIR = ROOT / "data/day20_demo/resumes"
EXPECTED_DIR = ROOT / "data/day20_demo/expected_results"

CANDIDATES = [
    "CAND-002",
    "CAND-003",
    "CAND-005",
    "CAND-006",
    "CAND-007",
    "CAND-009",
    "CAND-010",
]

for cid in CANDIDATES:
    path = RESUME_DIR / f"{cid}.docx"
    expected_path = EXPECTED_DIR / f"{cid}.json"

    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    expected = json.loads(expected_path.read_text(encoding="utf-8"))

    print("\n" + "=" * 70)
    print(cid, "-", expected["target_role"])
    print("Expected skills:", expected["skills"])
    print("-" * 70)
    print(text)
