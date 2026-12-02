"""Bounded asynchronous orchestration for independent candidate sessions.

The orchestrator accepts the existing Day 24 STT and downstream analysis as
injected callables. Synchronous providers run in worker threads; async providers
are awaited directly. STT concurrency is bounded separately from candidate
session concurrency to avoid loading/running too many CPU Whisper jobs at once.
"""
from __future__ import annotations

import asyncio
import inspect
import time
import uuid
from dataclasses import asdict, dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class ScreeningSessionResult:
    candidate_id: str
    session_id: str
    status: str
    transcript: Any = None
    analysis: Any = None
    elapsed_seconds: float = 0.0
    error_type: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ConcurrentScreeningOrchestrator:
    """Run candidate sessions concurrently with bounded STT/analysis stages."""

    def __init__(
        self,
        *,
        max_candidate_sessions: int = 5,
        max_concurrent_stt: int = 1,
        max_concurrent_analysis: int = 2,
    ) -> None:
        if min(max_candidate_sessions, max_concurrent_stt, max_concurrent_analysis) < 1:
            raise ValueError("All concurrency limits must be >= 1")
        self.max_candidate_sessions = max_candidate_sessions
        self.max_concurrent_stt = max_concurrent_stt
        self.max_concurrent_analysis = max_concurrent_analysis
        self._session_slots = asyncio.Semaphore(max_candidate_sessions)
        self._stt_slots = asyncio.Semaphore(max_concurrent_stt)
        self._analysis_slots = asyncio.Semaphore(max_concurrent_analysis)
        self._active_candidates: set[str] = set()
        self._active_lock = asyncio.Lock()

    @staticmethod
    async def _invoke(function: Callable[..., Any], *args: Any) -> Any:
        if inspect.iscoroutinefunction(function):
            return await function(*args)
        return await asyncio.to_thread(function, *args)

    async def run_candidate(
        self,
        candidate_id: str,
        audio_input: Any,
        *,
        transcribe: Callable[[Any], Any],
        analyze: Callable[[Any], Any],
    ) -> ScreeningSessionResult:
        if not isinstance(candidate_id, str) or not candidate_id.strip():
            raise ValueError("candidate_id must be a non-empty string")

        session_id = str(uuid.uuid4())
        started = time.perf_counter()
        async with self._active_lock:
            if candidate_id in self._active_candidates:
                raise ValueError(f"Candidate already has an active session: {candidate_id}")
            self._active_candidates.add(candidate_id)

        try:
            async with self._session_slots:
                async with self._stt_slots:
                    transcript = await self._invoke(transcribe, audio_input)
                async with self._analysis_slots:
                    analysis = await self._invoke(analyze, transcript)
            return ScreeningSessionResult(
                candidate_id=candidate_id,
                session_id=session_id,
                status="completed",
                transcript=transcript,
                analysis=analysis,
                elapsed_seconds=round(time.perf_counter() - started, 6),
            )
        except Exception as exc:
            return ScreeningSessionResult(
                candidate_id=candidate_id,
                session_id=session_id,
                status="failed",
                elapsed_seconds=round(time.perf_counter() - started, 6),
                error_type=type(exc).__name__,
            )
        finally:
            async with self._active_lock:
                self._active_candidates.discard(candidate_id)
