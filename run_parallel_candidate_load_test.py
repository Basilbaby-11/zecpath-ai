"""Run a synthetic concurrency/isolation check; does not invoke real audio STT."""
from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

from orchestration import ConcurrentScreeningOrchestrator


async def run_batch(candidate_count: int) -> dict:
    active_stt = peak_stt = 0
    active_analysis = peak_analysis = 0
    lock = asyncio.Lock()

    async def fake_transcribe(payload: dict) -> dict:
        nonlocal active_stt, peak_stt
        async with lock:
            active_stt += 1
            peak_stt = max(peak_stt, active_stt)
        await asyncio.sleep(0.015)
        async with lock:
            active_stt -= 1
        return {"candidate_id": payload["candidate_id"], "text": payload["text"]}

    async def fake_analyze(transcript: dict) -> dict:
        nonlocal active_analysis, peak_analysis
        async with lock:
            active_analysis += 1
            peak_analysis = max(peak_analysis, active_analysis)
        await asyncio.sleep(0.01)
        async with lock:
            active_analysis -= 1
        return {"candidate_id": transcript["candidate_id"], "normalized_answer": transcript["text"].strip()}

    orchestrator = ConcurrentScreeningOrchestrator(
        max_candidate_sessions=5,
        max_concurrent_stt=1,
        max_concurrent_analysis=2,
    )
    started = time.perf_counter()
    payloads = [
        {"candidate_id": f"candidate-{i:02d}", "text": f"synthetic answer {i:02d}"}
        for i in range(candidate_count)
    ]
    results = await asyncio.gather(*[
        orchestrator.run_candidate(
            payload["candidate_id"], payload,
            transcribe=fake_transcribe,
            analyze=fake_analyze,
        )
        for payload in payloads
    ])
    elapsed = time.perf_counter() - started
    isolated = all(
        result.candidate_id == result.transcript["candidate_id"] == result.analysis["candidate_id"]
        for result in results if result.status == "completed"
    )
    return {
        "candidate_count": candidate_count,
        "completed": sum(result.status == "completed" for result in results),
        "failed": sum(result.status == "failed" for result in results),
        "all_session_ids_unique": len({result.session_id for result in results}) == candidate_count,
        "candidate_data_isolated": isolated,
        "configured_limits": {"candidate_sessions": 5, "stt_workers": 1, "analysis_workers": 2},
        "observed_peak_concurrency": {"stt": peak_stt, "analysis": peak_analysis},
        "elapsed_seconds": round(elapsed, 4),
        "scope": "synthetic async orchestration only; no real audio, Faster-Whisper, API server, database or network calls",
    }


async def main() -> None:
    report = {
        "test_name": "parallel_candidate_session_simulation",
        "batches": [await run_batch(5), await run_batch(10)],
        "interpretation": "Validates bounded session orchestration and per-candidate isolation under synthetic load. It does not establish real-time audio/STT throughput or production capacity.",
    }
    output = Path(__file__).resolve().parent / "reports" / "DAY30_PARALLEL_CANDIDATE_SIMULATION.json"
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nSaved: {output}")


if __name__ == "__main__":
    asyncio.run(main())
