"""Small local micro-benchmark; reports timings, does not assert production throughput."""
from __future__ import annotations
import json
import time
from pathlib import Path
from screening_ai.transcript_processor import clean_transcript
from src.follow_up_engine import FollowUpEngine

ROOT = Path(__file__).resolve().parent
SAMPLES = [
    "Um, I built a recommendation model, tested it, and improved the F1 score.",
    "For example, in my project I designed an API and reduced processing time.",
    "I mean, I worked with Python, SQL, and machine learning models.",
] * 500

start = time.perf_counter()
cleaned = [clean_transcript(x) for x in SAMPLES]
transcript_seconds = time.perf_counter() - start

engine = FollowUpEngine()
start = time.perf_counter()
for index, answer in enumerate(cleaned):
    state = engine.new_state(f"bench-{index}", "Q1", "Describe a project.")
    engine.evaluate(state, answer)
followup_seconds = time.perf_counter() - start

report = {
    "benchmark_type": "local_micro_benchmark",
    "sample_count": len(SAMPLES),
    "transcript_cleanup_seconds": round(transcript_seconds, 6),
    "transcript_cleanup_records_per_second": round(len(SAMPLES) / transcript_seconds, 2) if transcript_seconds else None,
    "follow_up_evaluation_seconds": round(followup_seconds, 6),
    "follow_up_evaluations_per_second": round(len(SAMPLES) / followup_seconds, 2) if followup_seconds else None,
    "note": "Timing depends on hardware and Python version; this is a repeatable local baseline, not a production SLA or a before/after speedup claim."
}
out = ROOT / "outputs" / "day42_optimization_benchmark.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
