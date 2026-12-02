"""Conservative script/metadata-based language-mixing indicators.

This is not a language identification model. It flags mixed writing systems or
conflicting language metadata for review; transliterated speech needs an ASR
provider with token-level language tags for reliable detection.
"""
from typing import Any
import re

SCRIPT_PATTERNS = {
    "latin": re.compile(r"[A-Za-z]"),
    "malayalam": re.compile(r"[\u0D00-\u0D7F]"),
    "devanagari": re.compile(r"[\u0900-\u097F]"),
    "arabic": re.compile(r"[\u0600-\u06FF]"),
    "tamil": re.compile(r"[\u0B80-\u0BFF]"),
}

def analyze_language_mixing(text: str, *, language: str | None = None,
                            segment_languages: list[str] | None = None) -> dict[str, Any]:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    scripts = [name for name, pattern in SCRIPT_PATTERNS.items() if pattern.search(text)]
    langs = sorted({str(x).lower() for x in (segment_languages or []) if x})
    metadata_mixed = len(langs) > 1
    script_mixed = len(scripts) > 1
    mixed = script_mixed or metadata_mixed
    return {
        "mixed_language_indicator": mixed,
        "detected_scripts": scripts,
        "segment_languages": langs,
        "declared_language": language,
        "basis": "mixed_scripts_and_or_segment_language_metadata" if mixed else "script_and_metadata_heuristic",
        "confidence": "heuristic",
        "requires_review": mixed,
        "note": "Romanized Malayalam/Hindi cannot be reliably identified from script alone; use token-level ASR language metadata or a language-ID model.",
    }
