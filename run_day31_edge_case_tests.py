"""Run deterministic Day 31 edge-case scenarios and write a JSON report."""
from __future__ import annotations
import json
from pathlib import Path
from edge_case_handler.pipeline import EdgeCasePipeline

SCENARIOS=[
 ("E01","clear_audio",dict(transcript="I built a Python API.",duration_seconds=4)),
 ("E02","poor_asr_confidence",dict(transcript="I built an API",duration_seconds=3,stt_confidence=.2)),
 ("E03","silence",dict(transcript="",duration_seconds=2)),
 ("E04","partial_transcript",dict(transcript="Python",duration_seconds=2)),
 ("E05","malayalam_english_mixed_scripts",dict(transcript="ഞാൻ Python ഉപയോഗിക്കുന്നു",duration_seconds=3)),
 ("E06","background_noise_low_snr",dict(transcript="I built a Python API",duration_seconds=3,snr_db=4)),
 ("E07","clipped_audio",dict(transcript="I built a Python API",duration_seconds=3,clipped=True)),
 ("E08","conflicting_language_metadata",dict(transcript="I built an API",duration_seconds=3,declared_language="en",detected_language="ml")),
 ("E09","short_answer",dict(transcript="Yes",duration_seconds=2)),
 ("E10","stt_service_failure",dict(transcript=None,stt_failed=True)),
]

def main():
    pipeline=EdgeCasePipeline(max_retries=2)
    rows=[]
    for sid,name,kwargs in SCENARIOS:
        result=pipeline.evaluate(question_id=sid,**kwargs)
        rows.append({"scenario_id":sid,"scenario":name,**result})
    counts={}
    for row in rows: counts[row["action"]]=counts.get(row["action"],0)+1
    report={"day":31,"title":"Edge Case & Failure Handling","mode":"deterministic synthetic software scenarios",
            "scenario_count":len(rows),"action_counts":counts,"automatic_rejections":sum(bool(r.get("automatic_rejection")) for r in rows),
            "scenarios":rows,"limitations":[
             "No live microphone or telephony capture was exercised.",
             "SNR and clipping decisions require measurements supplied by the audio capture adapter; transcript text alone cannot detect background noise.",
             "Faster-Whisper confidence is not calibrated by the current adapter; a provided confidence value is advisory only.",
             "Romanized Malayalam/Hindi cannot be reliably identified from Latin script alone; mixed scripts and conflicting language metadata are routed for review.",
             "These deterministic checks do not establish production acoustic accuracy or language-identification performance."]}
    out=Path(__file__).resolve().parent/"reports"/"day31"/"DAY31_EDGE_CASE_TEST_REPORT.json"
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="scenarios"},indent=2)); print(f"Saved: {out}")
if __name__=="__main__": main()
