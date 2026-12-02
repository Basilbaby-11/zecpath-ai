"""Render a structured interview report as readable Markdown."""
from __future__ import annotations
def render_markdown(report: dict) -> str:
    c=report["candidate"]; p=report["overall_hr_performance"]
    lines=[f"# Interview Summary — {c['candidate_name']}",
           f"- Candidate ID: {c['candidate_id']}",f"- Role: {c['role']}",f"- Interview date: {c['interview_date']}",
           "", "## Overall HR performance",
           f"- Combined evidence score: {p['score'] if p['score'] is not None else 'Not available'}",
           f"- Interpretation: {p['interpretation']}",f"- Score coverage: {p['score_coverage']}",
           "", "## Candidate strengths"]
    lines += [f"- {x}" for x in report["candidate_strengths"]] or ["- Not supplied"]
    lines += ["","## Development areas"]
    lines += [f"- {x}" for x in report["development_areas"]] or ["- Not supplied"]
    lines += ["","## Job-related work-style indicators"]
    lines += [f"- {x}" for x in report["job_related_work_style_indicators"]] or ["- Not supplied"]
    lines += ["","## Risk flags"]
    lines += [f"- {x}" for x in report["risk_flags"]] or ["- None supplied"]
    lines += ["","## Inconsistencies"]
    lines += [f"- [{x['status']}] {x['description']} — Evidence: {x['evidence']}" for x in report["inconsistencies"]] or ["- None flagged"]
    for key,title in [("communication_summary","Communication"),("behavioral_signal_summary","Behavioral signals"),("hr_interview_summary","HR interview"),("aptitude_summary","Aptitude")]:
        lines += ["",f"## {title}",f"```json"]
        import json
        lines.append(json.dumps(report[key],indent=2,ensure_ascii=False))
        lines.append("```")
    lines += ["","## Natural-language summary",report["natural_language_summary"],"",
              "> Human review required. This report is decision support, not a hiring decision."]
    return "\\n".join(lines)+"\\n"
