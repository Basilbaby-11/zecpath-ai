"""Rule-based resume skill extraction with normalization and confidence scoring.

The confidence value is a transparent heuristic score, not a calibrated probability.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PARSER_VERSION = "1.0.0"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DICTIONARY_PATH = PROJECT_ROOT / "data" / "skill_dictionary.json"

# Skills whose names are too short/common to match safely as standalone words.
_SHORT_OR_AMBIGUOUS = {"R", "C", "Go", "CV", "DL", "ML", "TS", "JS", "C#"}
_PROFICIENCY_PATTERNS = [
    (re.compile(r"\b(expert|advanced|proficient|highly skilled)\b", re.I), "advanced"),
    (re.compile(r"\b(intermediate|working knowledge)\b", re.I), "intermediate"),
    (re.compile(r"\b(beginner|basic(?: knowledge)?|familiar with|learning)\b", re.I), "beginner"),
]


def _normalize_text(value: str) -> str:
    """Normalize whitespace and common separators while retaining useful punctuation."""
    value = value.replace("\u2010", "-").replace("\u2011", "-").replace("\u2013", "-")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def _term_pattern(term: str) -> re.Pattern[str]:
    """Create a case-insensitive pattern that avoids matching inside larger words."""
    escaped = re.escape(term.strip())
    escaped = escaped.replace(r"\ ", r"\s+")
    # Permit optional dots in common technology names, e.g. Node.js / Nodejs.
    escaped = escaped.replace(r"\.", r"\.?")
    return re.compile(r"(?<![A-Za-z0-9+#])" + escaped + r"(?![A-Za-z0-9+#])", re.I)


def load_skill_dictionary(path: str | Path | None = None) -> list[dict[str, Any]]:
    """Load and minimally validate the master skill dictionary."""
    dictionary_path = Path(path) if path else DEFAULT_DICTIONARY_PATH
    with dictionary_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    skills = payload.get("skills")
    if not isinstance(skills, list):
        raise ValueError("Skill dictionary must contain a 'skills' list.")
    allowed_categories = {
        "programming_language", "framework", "tool", "domain", "soft_skill", "other"
    }
    for item in skills:
        if not isinstance(item, dict) or not item.get("name"):
            raise ValueError("Each dictionary entry must be an object with a name.")
        if item.get("category") not in allowed_categories:
            raise ValueError(f"Unsupported category for skill: {item.get('name')}")
        item.setdefault("aliases", [])
        item.setdefault("expands_to", [])
    return skills


def _find_occurrences(text: str, term: str) -> list[re.Match[str]]:
    """Find safe term occurrences; short ambiguous terms require stronger context."""
    if not term.strip():
        return []
    if term in _SHORT_OR_AMBIGUOUS:
        # Require a skills heading/list or a clear technology-related context.
        safe_context = re.search(
            r"\b(skills?|technologies|programming|developer|engineer|stack)\b",
            text, re.I
        )
        if not safe_context:
            return []
        if term in {"R", "C", "Go", "CV", "DL", "ML", "TS", "JS"}:
            # Do not match these short aliases globally; canonical/long aliases still work.
            return []
    return list(_term_pattern(term).finditer(text))


def _infer_proficiency(evidence: str, skill_name: str) -> str | None:
    """Infer the nearest explicitly stated proficiency for this skill."""
    skill_match = _term_pattern(skill_name).search(evidence)
    if not skill_match:
        return None
    candidates = []
    for pattern, level in _PROFICIENCY_PATTERNS:
        for match in pattern.finditer(evidence):
            distance = min(
                abs(match.end() - skill_match.start()),
                abs(skill_match.end() - match.start()),
            )
            # Avoid attaching a proficiency adjective to a different skill
            # when the two mentions are separated by a sentence boundary.
            between = evidence[min(match.end(), skill_match.end()):max(match.start(), skill_match.start())]
            if re.search(r"[.;!?]", between):
                continue
            candidates.append((distance, level))
    return min(candidates, default=(0, None), key=lambda item: item[0])[1]


def _confidence(text: str, match: re.Match[str], term: str, canonical: str) -> float:
    """Return a deterministic heuristic confidence score between 0 and 1."""
    score = 0.96 if term.casefold() == canonical.casefold() else 0.90
    start = max(0, match.start() - 100)
    end = min(len(text), match.end() + 100)
    context = text[start:end].casefold()
    if re.search(r"\b(skills?|technical skills|technologies|proficient|experienced|worked with|built|developed|implemented|used)\b", context):
        score += 0.03
    if len(term) <= 2:
        score -= 0.10
    return round(min(0.99, max(0.50, score)), 2)


def extract_skills(
    resume_text: str,
    dictionary_path: str | Path | None = None,
    include_stack_components: bool = True,
) -> list[dict[str, Any]]:
    """Extract, normalize, deduplicate, and score skills from full resume text.

    Output objects match the skill definition in ``resume_schema.json``.
    """
    if not isinstance(resume_text, str):
        raise TypeError("resume_text must be a string")
    text = _normalize_text(resume_text)
    if not text:
        return []

    dictionary = load_skill_dictionary(dictionary_path)
    found: dict[str, dict[str, Any]] = {}

    # Longer terms first prevents a shorter alias from taking priority over a phrase.
    entries = sorted(dictionary, key=lambda item: len(item["name"]), reverse=True)
    for item in entries:
        canonical = item["name"]
        terms = [canonical, *item.get("aliases", [])]
        matches: list[tuple[re.Match[str], str]] = []
        for term in sorted(set(terms), key=len, reverse=True):
            for match in _find_occurrences(text, term):
                matches.append((match, term))
        if not matches:
            continue

        # Use the strongest single occurrence as the evidence; duplicates are collapsed.
        match, matched_term = max(
            matches,
            key=lambda pair: _confidence(text, pair[0], pair[1], canonical),
        )
        left = max(0, match.start() - 45)
        right = min(len(text), match.end() + 45)
        evidence = text[left:right].strip()
        confidence = _confidence(text, match, matched_term, canonical)
        key = canonical.casefold()

        candidate = {
            "skill_id": re.sub(r"[^a-z0-9]+", "-", canonical.casefold()).strip("-"),
            "name": canonical,
            "category": item["category"],
            "proficiency": _infer_proficiency(evidence, canonical),
            "years_experience": None,
            "evidence": evidence,
            "confidence": confidence,
        }
        existing = found.get(key)
        if existing is None or confidence > existing["confidence"]:
            found[key] = candidate

        if include_stack_components:
            for component in item.get("expands_to", []):
                component_item = next(
                    (entry for entry in dictionary
                     if entry["name"].casefold() == component.casefold()),
                    None,
                )
                if component_item is None:
                    continue
                component_key = component.casefold()
                stack_candidate = {
                    "skill_id": re.sub(r"[^a-z0-9]+", "-", component.casefold()).strip("-"),
                    "name": component,
                    "category": component_item["category"],
                    "proficiency": None,
                    "years_experience": None,
                    "evidence": evidence,
                    "confidence": min(confidence, 0.92),
                }
                prior = found.get(component_key)
                if prior is None or stack_candidate["confidence"] > prior["confidence"]:
                    found[component_key] = stack_candidate

    # Stable output ordering makes tests and downstream processing reproducible.
    return sorted(found.values(), key=lambda skill: (skill["name"].casefold()))


def extract_skills_from_file(
    resume_text_path: str | Path,
    dictionary_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Extract skills from a previously extracted UTF-8 text file."""
    path = Path(resume_text_path)
    return extract_skills(path.read_text(encoding="utf-8"), dictionary_path=dictionary_path)


def process_resume_file(
    file_path: str | Path,
    output_dir: str | Path | None = None,
    dictionary_path: str | Path | None = None,
) -> dict[str, Any]:
    
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Resume not found: {path}")

    extension = path.suffix.lower()
    if extension == ".txt":
        resume_text = path.read_text(encoding="utf-8")
    elif extension in {".pdf", ".docx"}:
        # Import only when document extraction is needed.
        from parsers.resume_extractor import extract_resume
        resume_text = extract_resume(path)["extracted_text"]
    else:
        raise ValueError("Supported input formats: .txt, .pdf, .docx")

    skills = extract_skills(resume_text, dictionary_path=dictionary_path)
    result = {
        "source_document": path.name,
        "extraction_status": "success",
        "skill_count": len(skills),
        "skills": skills,
    }

    destination = Path(output_dir) if output_dir else PROJECT_ROOT / "data" / "extracted_resumes"
    destination.mkdir(parents=True, exist_ok=True)
    output_path = destination / f"{path.stem}_skills.json"
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    result["output_file"] = str(output_path)
    return result


def main() -> int:
    """Command-line entry point for independent skill extraction."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Extract normalized skills from a TXT, PDF, or DOCX resume."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Path to a .txt, .pdf, or .docx resume. If omitted, process data/sample_resumes/",
    )
    parser.add_argument(
        "--input-dir",
        default=str(PROJECT_ROOT / "data" / "sample_resumes"),
        help="Directory used when no input file is supplied.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(PROJECT_ROOT / "data" / "extracted_resumes"),
        help="Directory for generated *_skills.json files.",
    )
    parser.add_argument(
        "--dictionary",
        default=None,
        help="Optional path to a custom skill_dictionary.json.",
    )
    args = parser.parse_args()

    if args.input:
        files = [Path(args.input)]
    else:
        input_dir = Path(args.input_dir)
        if not input_dir.is_dir():
            parser.error(f"Input directory does not exist: {input_dir}")
        files = sorted(
            item for item in input_dir.iterdir()
            if item.is_file() and item.suffix.lower() in {".txt", ".pdf", ".docx"}
        )
        if not files:
            print(f"No .txt, .pdf, or .docx resumes found in {input_dir}")
            return 0

    failed = 0
    for file_path in files:
        try:
            result = process_resume_file(
                file_path,
                output_dir=args.output_dir,
                dictionary_path=args.dictionary,
            )
            print(f"\nSUCCESS: {file_path.name}")
            print(f"Skills extracted: {result['skill_count']}")
            for skill in result["skills"]:
                print(
                    f"  - {skill['name']} "
                    f"| {skill['category']} "
                    f"| confidence={skill['confidence']}"
                )
            print(f"JSON saved: {result['output_file']}")
        except Exception as exc:
            failed += 1
            print(f"FAILED: {file_path} — {exc}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
