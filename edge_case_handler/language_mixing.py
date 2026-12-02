"""Conservative language/script metadata checks; no unsupported language claims."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional
import re

@dataclass(frozen=True)
class LanguageMixResult:
    status: str
    reasons: list[str]
    detected_scripts: list[str]
    human_review_required: bool
    def to_dict(self): return asdict(self)

_DEVANAGARI = re.compile(r"[\u0900-\u097F]")
_MALAYALAM = re.compile(r"[\u0D00-\u0D7F]")
_LATIN = re.compile(r"[A-Za-z]")

def assess_language_mixing(transcript: str, *, declared_language: Optional[str] = None,
                           detected_language: Optional[str] = None) -> LanguageMixResult:
    text=transcript or ""
    scripts=[]
    if _LATIN.search(text): scripts.append("ENG")
    if _DEVANAGARI.search(text): scripts.append("devanagari")
    if _MALAYALAM.search(text): scripts.append("malayalam")
    reasons=[]
    if len(scripts)>1: reasons.append("mixed_scripts_detected")
    if declared_language and detected_language and declared_language.lower()!=detected_language.lower():
        reasons.append("language_metadata_conflict")
    # Romanized Malayalam/Hindi cannot reliably be inferred from Latin characters alone.
    review=bool(reasons)
    return LanguageMixResult("human_review" if review else "no_conflict_detected", reasons, scripts, review)
