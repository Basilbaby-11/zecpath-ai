import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.interview_summary_generator import InterviewSummaryGenerator
from src.report_renderer import render_markdown
analysis=json.loads((ROOT/"data/sample_interview_analysis.json").read_text(encoding="utf-8"))
generator=InterviewSummaryGenerator(ROOT/"config/interview_summary_config.json")
report=generator.generate(analysis)
(ROOT/"outputs").mkdir(exist_ok=True)
(ROOT/"outputs/sample_hr_summary_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
(ROOT/"outputs/sample_hr_summary_report.md").write_text(render_markdown(report),encoding="utf-8")
print(json.dumps(report,indent=2,ensure_ascii=False))
print("\nGenerated JSON and Markdown reports in outputs/")
