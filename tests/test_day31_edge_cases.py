import pytest
from edge_case_handler.audio_quality import assess_audio_quality
from edge_case_handler.language_mixing import assess_language_mixing
from edge_case_handler.missing_answers import assess_missing_answer
from edge_case_handler.noise_detection import assess_noise
from edge_case_handler.failure_manager import FailureManager
from edge_case_handler.pipeline import EdgeCasePipeline

# Audio quality (4)
def test_clear_audio_is_acceptable(): assert assess_audio_quality(transcript="I built a Python API.",duration_seconds=3).status=="acceptable"
def test_empty_transcript_is_not_scoreable(): assert not assess_audio_quality(transcript="").scoreable
def test_low_asr_confidence_requests_retry(): assert assess_audio_quality(transcript="some words",stt_confidence=.2).retry_recommended
def test_clipped_audio_is_unusable(): assert assess_audio_quality(transcript="some words",clipped=True).status=="unusable"

# Language mixing (4)
def test_latin_script_has_no_script_conflict(): assert not assess_language_mixing("I use Python").human_review_required
def test_mixed_malayalam_english_scripts_route_to_review(): assert assess_language_mixing("ഞാൻ Python ഉപയോഗിക്കുന്നു").status=="human_review"
def test_devanagari_and_latin_route_to_review(): assert assess_language_mixing("मैं Python जानता हूँ").human_review_required
def test_conflicting_language_metadata_routes_to_review(): assert assess_language_mixing("hello there",declared_language="en",detected_language="ml").human_review_required

# Missing answers (3)
def test_missing_answer_is_retryable(): assert assess_missing_answer(None).retry_recommended
def test_short_answer_is_not_scoreable(): assert not assess_missing_answer("Yes").scoreable
def test_candidate_decline_is_not_scored_or_retried():
    r=assess_missing_answer("",explicit_decline=True); assert r.status=="declined" and not r.scoreable and not r.retry_recommended

# Noise measurements (3)
def test_unmeasured_noise_is_not_claimed_clear(): assert assess_noise().status=="not_measured"
def test_low_snr_requests_retry(): assert assess_noise(snr_db=4).retry_recommended
def test_clipping_ratio_requests_retry(): assert assess_noise(clipping_ratio=.1).retry_recommended

# Failure routing (3)
def test_retries_are_bounded_then_follow_up():
    m=FailureManager(max_retries=2)
    assert m.handle(question_id="q1",failure_type="silence").action=="retry"
    assert m.handle(question_id="q1",failure_type="silence").action=="retry"
    assert m.handle(question_id="q1",failure_type="silence").action=="mark_for_follow_up"
def test_language_conflict_goes_to_human_review(): assert FailureManager().handle(question_id="q",failure_type="mixed_language").action=="human_review"
def test_stt_failure_preserves_previous_answers_and_never_rejects():
    d=FailureManager().handle(question_id="q",failure_type="stt_service_failure",retryable=False)
    assert d.action=="mark_for_follow_up" and d.preserve_previous_answers and not d.automatic_rejection

# Pipeline (2)
def test_pipeline_accepts_clear_answer_for_review_not_auto_selection():
    r=EdgeCasePipeline().evaluate(question_id="q1",transcript="I developed a Python REST API.",duration_seconds=4)
    assert r["action"]=="accept_for_screening_review" and r["scoreable"] and not r["automatic_rejection"]
def test_pipeline_does_not_score_mixed_script_transcript():
    r=EdgeCasePipeline().evaluate(question_id="q2",transcript="ഞാൻ Python ഉപയോഗിക്കുന്നു",duration_seconds=4)
    assert r["action"]=="human_review" and not r["scoreable"]
