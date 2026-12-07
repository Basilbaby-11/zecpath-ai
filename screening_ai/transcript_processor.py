"""Deterministic transcript cleanup; original ASR text remains separately stored."""
from __future__ import annotations

import re
import unicodedata

_FILLERS = ("you know", "i mean", "kind of", "sort of", "uh", "um", "erm", "hmm", "ah")
_FILLER_PATTERN = re.compile(
    r"(?<!\w)(?:" + "|".join(re.escape(x) for x in sorted(_FILLERS, key=len, reverse=True)) + r")(?!\w)",
    flags=re.IGNORECASE,
)
_SPACE_BEFORE_PUNCTUATION = re.compile(r"\s+([,.;:!?])")
_REPEATED_END_PUNCTUATION = re.compile(r"([.!?]){2,}")


def clean_transcript(text: str, *, remove_fillers: bool = True, lowercase: bool = False) -> str:
    """Normalize Unicode and spacing without mutating source transcript.

    Fillers are removed only as complete tokens/phrases, never as substrings of
    other words. Contractions and technical tokens remain intact.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    cleaned = unicodedata.normalize("NFKC", text)
    cleaned = cleaned.replace("\u2018", "'").replace("\u2019", "'")
    cleaned = cleaned.replace("\u201c", '"').replace("\u201d", '"')
    cleaned = cleaned.replace("\u00a0", " ")
    if remove_fillers:
        cleaned = _FILLER_PATTERN.sub(" ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = re.sub(r"^[,;:]+\s*", "", cleaned)
    cleaned = re.sub(r"\s*[,;:]+\s*([.!?])", r"\1", cleaned)
    cleaned = _SPACE_BEFORE_PUNCTUATION.sub(r"\1", cleaned)
    cleaned = re.sub(r"([,;:])(?=\S)", r"\1 ", cleaned)
    cleaned = _REPEATED_END_PUNCTUATION.sub(r"\1", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if cleaned:
        cleaned = cleaned[0].upper() + cleaned[1:]
        if cleaned[-1] not in ".!?":
            cleaned += "."
    return cleaned.lower() if lowercase else cleaned
