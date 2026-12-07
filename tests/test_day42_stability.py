import math
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.follow_up_engine import AnswerAnalyzer, FollowUpEngine, NextAction
from src.hr_interview_scoring import HRInterviewScoringEngine
from screening_ai.transcript_processor import clean_transcript
from screening_scoring.scoring_engine import _clamp


def test_example_phrase_detection_uses_word_boundaries():
    a = AnswerAnalyzer().analyze("For example, in my project I built a classifier.")
    assert a.has_example is True


def test_duplicate_answer_stops_follow_up_loop():
    engine = FollowUpEngine()
    state = engine.new_state("s", "q", "Describe your project.")
    first = engine.evaluate(state, "I built a small project.")
    assert first.eligible
    engine.record_follow_up(state, first)
    repeated = engine.evaluate(state, "I built a small project.")
    assert repeated.eligible is False
    assert repeated.next_action == NextAction.MARK_INSUFFICIENT_EVIDENCE
    assert repeated.reason == "DUPLICATE_ANSWER_DETECTED"


def test_answer_analyzer_rejects_non_string():
    with pytest.raises(TypeError):
        AnswerAnalyzer().analyze(123)


def test_restored_state_rejects_invalid_counters():
    from src.follow_up_engine import ConversationState
    data = ConversationState("s", "q", "question").to_dict()
    data["follow_up_count"] = 3
    data["max_follow_ups"] = 2
    with pytest.raises(ValueError):
        ConversationState.from_dict(data)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf"), "bad"])
def test_hr_scoring_rejects_non_finite_or_non_numeric(value):
    with pytest.raises(ValueError):
        HRInterviewScoringEngine().score_question({"question_id": "Q", "answer_relevance": value})


@pytest.mark.parametrize("value", [float("nan"), float("inf"), "bad"])
def test_screening_clamp_rejects_invalid_numeric(value):
    with pytest.raises(ValueError):
        _clamp(value)


def test_transcript_cleanup_preserves_words_containing_filler_substrings():
    cleaned = clean_transcript("The umbrella was useful; I mean, we tested it.")
    assert "umbrella" in cleaned.lower()
    assert "mean" not in cleaned.lower()


def test_transcript_cleanup_preserves_contractions_and_normalizes_spacing():
    cleaned = clean_transcript("I\u2019m ready  !!  We tested it , carefully")
    assert cleaned == "I'm ready! We tested it, carefully."


def test_transcript_cleanup_can_retain_fillers_for_audit():
    raw = "Um, I built it."
    assert "Um" in clean_transcript(raw, remove_fillers=False)
