"""Day 28 – Consolidate Day 25/26/27 outputs into recruiter-ready reports."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from xml.sax.saxutils import escape

def _unique(items):
    """Deduplicate scalar and structured entity values without flattening their types."""
    result=[]
    seen=set()
    for item in items:
        if item is None or item == "":
            continue
        if isinstance(item, str):
            value=item.strip()
            key=("str",value.casefold())
            item_out=value
        else:
            item_out=item
            key=("json",json.dumps(item,sort_keys=True,ensure_ascii=False,default=str))
        if key not in seen:
            seen.add(key)
            result.append(item_out)
    return result

def _excerpt(text: str, limit: int=280) -> str:
    clean=re.sub(r"\s+"," ",str(text or "")).strip()
    if len(clean)<=limit: return clean
    return clean[:limit].rsplit(" ",1)[0].rstrip(".,;:") + "…"

class ScreeningReportBuilder:
    """Build an evidence-based recruiter report from Day 25, 26 and 27 JSON outputs."""

    def build(self, day25_records: List[Dict[str, Any]], day26_result: Optional[Dict[str, Any]]=None,
              day27_result: Optional[Dict[str, Any]]=None, *, candidate_id: Optional[str]=None,
              candidate_name: Optional[str]=None, role_title: Optional[str]=None,
              application_id: Optional[str]=None) -> Dict[str, Any]:
        day26_result=day26_result or {}
        day27_result=day27_result or {}
        if not isinstance(day25_records,list):
            raise TypeError("day25_records must be a list of Day 25 batch records")

        # Consolidate entity values only when explicitly extracted by Day 25.
        extracted={"skills":[],"experience":[],"availability":[],"salary_expectation":[]}
        answers=[]
        missing_by_question=[]
        for record in day25_records:
            understanding=record.get("understanding_result") or {}
            entities=understanding.get("entities") or {}
            for key in extracted:
                value=entities.get(key)
                if isinstance(value,list): extracted[key].extend(value)
                elif isinstance(value,dict):
                    if value: extracted[key].append(value)
                elif value not in (None,"",[],{}): extracted[key].append(value)
            stt=record.get("stt_result") or {}
            tm=(understanding.get("metadata") or {}).get("transcript_metadata") or {}
            answer=str(stt.get("text") or tm.get("text") or record.get("answer") or "")
            qid=tm.get("question_id") or record.get("question_id") or record.get("audio_file") or f"question_{len(answers)+1}"
            missing=list(understanding.get("missing_fields") or [])
            if missing:
                missing_by_question.append({"question_id":qid,"question":record.get("question"),"missing_fields":missing})
            answers.append({
                "question_id":qid,
                "question":record.get("question") or "Question not supplied",
                "answer":answer,
                "answer_summary":_excerpt(answer),
                "detected_intents":understanding.get("intents") or ([understanding.get("intent")] if understanding.get("intent") else []),
                "confirmed_skills":entities.get("skills") or [],
                "is_complete":understanding.get("is_complete"),
                "is_vague":understanding.get("is_vague"),
                "missing_fields":missing,
                "off_topic":bool(understanding.get("is_off_topic",False))
            })

        extracted["skills"]=_unique(extracted["skills"])
        for key in ("experience","availability","salary_expectation"):
            extracted[key]=_unique(extracted[key])
        # Question-level score mapping.
        score_map={x.get("question_id"):x for x in day26_result.get("question_scores",[]) if x.get("question_id")}
        for answer in answers:
            qscore=score_map.get(answer["question_id"],{})
            answer["screening_score"]=qscore.get("score")
            answer["score_status"]=qscore.get("status","not_available")
            answer["score_parameter_breakdown"]=qscore.get("parameter_scores",{})
            answer["score_review_reasons"]=qscore.get("review_reasons",[])

        strengths=[]
        if extracted["skills"]:
            strengths.append({"title":"Skills identified in screening","evidence":", ".join(extracted["skills"]),
                              "source":"Day 25 entity extraction"})
        for answer in answers:
            if answer["answer"] and len(answer["answer"].split())>=20 and answer["detected_intents"]:
                strengths.append({"title":"Detailed response provided",
                                  "evidence":f"{answer['question_id']}: {_excerpt(answer['answer'],180)}",
                                  "source":"Candidate transcript"})
                break
        if any(a.get("is_complete") is True for a in answers):
            strengths.append({"title":"At least one response marked complete","evidence":"Day 25 answer validation marked one or more responses complete.","source":"Day 25 validation"})

        risks=[]
        if day26_result.get("status")=="REVIEW_REQUIRED":
            risks.append({"level":"review","title":"Screening score requires recruiter review",
                          "evidence":f"Day 26 status: {day26_result.get('status')}; score: {day26_result.get('screening_score')}.",
                          "source":"Day 26 screening result"})
        if missing_by_question:
            risks.append({"level":"review","title":"Missing answer information",
                          "evidence":"Some answers have missing fields: " + "; ".join(
                              f"{x['question_id']}: {', '.join(x['missing_fields'])}" for x in missing_by_question),
                          "source":"Day 25 answer validation"})
        contradictions=day27_result.get("potential_contradictions") or []
        for item in contradictions:
            risks.append({"level":"review","title":"Potential contradictory statements",
                          "evidence":item.get("explanation") or item.get("topic") or "Potential conflict detected.",
                          "source":"Day 27 signal analysis"})
        if day27_result.get("behavioral_indicators",{}).get("hesitation_observed"):
            risks.append({"level":"context","title":"Hesitation indicators observed",
                          "evidence":f"{day27_result.get('communication_metrics',{}).get('total_filler_count',0)} filler-word occurrence(s) detected. This is a descriptive signal, not evidence of ability or suitability.",
                          "source":"Day 27 transcript analysis"})
        if day27_result.get("behavioral_indicators",{}).get("uncertainty_language_observed"):
            risks.append({"level":"context","title":"Uncertainty language observed",
                          "evidence":"One or more configured uncertainty phrases were detected; recruiter should interpret in context.",
                          "source":"Day 27 transcript analysis"})

        missing_data=[]
        for field,label in [
            ("experience","Total professional experience"),
            ("salary_expectation","Salary expectation"),
            ("availability","Joining availability / notice period")
        ]:
            if not extracted[field]:
                missing_data.append({"field":field,"label":label,"status":"not_provided_or_not_extracted"})
        if missing_by_question:
            missing_data.append({"field":"question_required_details","label":"Question-specific required details",
                                 "status":"missing","details":missing_by_question})

        comm=day27_result.get("communication_metrics") or {}
        sentiment=day27_result.get("sentiment_summary") or {}
        overall_score=day26_result.get("screening_score")
        human_review=bool(day26_result.get("human_review_required",False) or
                          day27_result.get("human_review_required",False) or contradictions or missing_by_question)
        return {
            "report_type":"AI Candidate Screening Report",
            "report_version":"1.0",
            "generated_at":datetime.now(timezone.utc).isoformat(),
            "candidate":{"candidate_id":candidate_id or day26_result.get("candidate_id") or day27_result.get("candidate_id") or "NOT_PROVIDED",
                         "candidate_name":candidate_name or "Not provided",
                         "application_id":application_id or day26_result.get("application_id") or "NOT_PROVIDED",
                         "role_title":role_title or "Not provided"},
            "screening_overview":{
                "overall_screening_score":overall_score,"score_scale":day26_result.get("score_scale","0-100"),
                "screening_status":day26_result.get("status","NOT_AVAILABLE"),
                "human_review_required":human_review,
                "questions_received":len(day25_records),
                "questions_scored":day26_result.get("scored_question_count",sum(1 for a in answers if a["screening_score"] is not None))
            },
            "key_answers":answers,
            "strengths":strengths,
            "risks_and_review_items":risks,
            "missing_data":missing_data,
            "recruiter_highlights":{
                "salary_expectation":extracted["salary_expectation"] or "Not provided / not extracted",
                "availability":extracted["availability"] or "Not provided / not extracted",
                "skill_confirmations":extracted["skills"],
                "experience":extracted["experience"] or "Not provided / not extracted"
            },
            "communication_summary":{
                "average_speaking_rate_wpm":comm.get("average_speaking_rate_wpm"),
                "total_filler_count":comm.get("total_filler_count"),
                "total_pause_count":comm.get("total_pause_count"),
                "sentiment_summary":sentiment,
                "potential_contradiction_count":len(contradictions),
                "interpretation":"Descriptive transcript indicators only. Do not use sentiment, pauses, filler words or speaking pace as standalone hiring criteria."
            },
            "source_versions":{"day25":"Answer Understanding Engine","day26":day26_result.get("scoring_version","unknown"),
                               "day27":day27_result.get("analysis_version","unknown")},
            "disclaimer":"This report summarizes automated signals and extracted information. It is not an automated hiring decision. Recruiters must verify evidence, consider context and make decisions through a fair human review."
        }

def build_screening_report(day25_records, day26_result=None, day27_result=None, **kwargs):
    return ScreeningReportBuilder().build(day25_records,day26_result,day27_result,**kwargs)

def export_json(report: Dict[str, Any], output_path: str) -> str:
    target=Path(output_path); target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,indent=4,ensure_ascii=False),encoding="utf-8")
    return str(target)

def export_pdf(report: Dict[str, Any], output_path: str) -> str:
    """Create a readable recruiter PDF. Requires reportlab."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
    except ImportError as exc:
        raise RuntimeError("PDF export requires reportlab. Install with: python -m pip install reportlab") from exc

    target=Path(output_path); target.parent.mkdir(parents=True,exist_ok=True)
    doc=SimpleDocTemplate(str(target),pagesize=A4,rightMargin=17*mm,leftMargin=17*mm,topMargin=16*mm,bottomMargin=16*mm)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle",parent=styles["Title"],fontSize=19,leading=23,textColor=colors.HexColor("#16324F"),alignment=TA_CENTER,spaceAfter=8))
    styles.add(ParagraphStyle(name="Section",parent=styles["Heading2"],fontSize=12,leading=15,textColor=colors.HexColor("#16324F"),spaceBefore=10,spaceAfter=5))
    styles.add(ParagraphStyle(name="Small",parent=styles["BodyText"],fontSize=8.5,leading=11))
    styles.add(ParagraphStyle(name="Tiny",parent=styles["BodyText"],fontSize=7.5,leading=9))
    story=[]
    esc=lambda v: escape(str(v if v is not None else "Not available")).replace("\n","<br/>")
    story.append(Paragraph("AI Candidate Screening Report",styles["ReportTitle"]))
    c=report.get("candidate",{})
    story.append(Paragraph(f"<b>Candidate:</b> {esc(c.get('candidate_name'))} &nbsp;&nbsp; <b>ID:</b> {esc(c.get('candidate_id'))}",styles["BodyText"]))
    story.append(Paragraph(f"<b>Role:</b> {esc(c.get('role_title'))} &nbsp;&nbsp; <b>Application:</b> {esc(c.get('application_id'))}",styles["BodyText"]))
    story.append(Spacer(1,8))
    overview=report.get("screening_overview",{})
    overview_data=[
        ["Overall score",str(overview.get("overall_screening_score") if overview.get("overall_screening_score") is not None else "Not available"),
         "Status",str(overview.get("screening_status","Not available"))],
        ["Questions scored",str(overview.get("questions_scored",0)),"Human review","Required" if overview.get("human_review_required") else "Not flagged"]
    ]
    table=Table(overview_data,colWidths=[33*mm,48*mm,30*mm,55*mm])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#EEF3F8")),("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#C8D2DC")),("FONTNAME",(0,0),(-1,-1),"Helvetica"),("FONTSIZE",(0,0),(-1,-1),8),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("PADDING",(0,0),(-1,-1),6)]))
    story += [table,Paragraph("Recruiter highlights",styles["Section"])]
    hi=report.get("recruiter_highlights",{})
    hi_data=[["Salary expectation",esc(hi.get("salary_expectation"))],["Availability",esc(hi.get("availability"))],
             ["Experience",esc(hi.get("experience"))],["Confirmed skills",esc(", ".join(hi.get("skill_confirmations",[])) or "None extracted")]]
    ht=Table(hi_data,colWidths=[42*mm,124*mm])
    ht.setStyle(TableStyle([("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#D4DCE5")),("BACKGROUND",(0,0),(0,-1),colors.HexColor("#F5F7FA")),("FONTSIZE",(0,0),(-1,-1),8),("VALIGN",(0,0),(-1,-1),"TOP"),("PADDING",(0,0),(-1,-1),5)]))
    story.append(ht)
    story.append(Paragraph("Key answers",styles["Section"]))
    for ans in report.get("key_answers",[]):
        story.append(KeepTogether([
            Paragraph(f"<b>{esc(ans.get('question_id'))}: {esc(ans.get('question'))}</b>",styles["BodyText"]),
            Paragraph(esc(ans.get("answer_summary")),styles["Small"]),
            Paragraph(f"<i>Score:</i> {esc(ans.get('screening_score'))} &nbsp; <i>Breakdown:</i> {esc(ans.get('score_parameter_breakdown') or 'Not available')} &nbsp; <i>Intents:</i> {esc(', '.join(ans.get('detected_intents',[])))} &nbsp; <i>Missing:</i> {esc(', '.join(ans.get('missing_fields',[])) or 'None reported')}",styles["Tiny"]),
            Spacer(1,5)
        ]))
    for title,key in [("Strengths","strengths"),("Risks and review items","risks_and_review_items"),("Missing data","missing_data")]:
        story.append(Paragraph(title,styles["Section"]))
        entries=report.get(key,[])
        if not entries:
            story.append(Paragraph("No items recorded.",styles["Small"]))
        else:
            for item in entries:
                if key=="strengths":
                    line=f"<b>{esc(item.get('title'))}</b> — {esc(item.get('evidence'))}"
                elif key=="risks_and_review_items":
                    line=f"<b>[{esc(item.get('level'))}] {esc(item.get('title'))}</b> — {esc(item.get('evidence'))}"
                else:
                    line=f"<b>{esc(item.get('label') or item.get('field'))}</b> — {esc(item.get('status'))}"
                story.append(Paragraph("• "+line,styles["Small"]))
    comm=report.get("communication_summary",{})
    story.append(Paragraph("Communication summary",styles["Section"]))
    story.append(Paragraph(
        f"Average speaking rate: {esc(comm.get('average_speaking_rate_wpm'))} WPM; "
        f"filler occurrences: {esc(comm.get('total_filler_count'))}; "
        f"pause gaps: {esc(comm.get('total_pause_count'))}; "
        f"sentiment counts: {esc(comm.get('sentiment_summary'))}; "
        f"potential contradictions: {esc(comm.get('potential_contradiction_count'))}.",styles["Small"]))
    story.append(Spacer(1,8))
    story.append(Paragraph("<b>Important:</b> "+esc(report.get("disclaimer")),styles["Tiny"]))
    story.append(Paragraph(esc(comm.get("interpretation")),styles["Tiny"]))
    doc.build(story)
    return str(target)
