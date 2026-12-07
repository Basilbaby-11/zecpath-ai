"""Unified Days 33–39 interview processing pipeline.

Inputs are structured interview session records. Day 35/36 perform transcript
heuristics. Day 37 and Day 38 require explicit rubric inputs for dimensions
that are not independently inferred. Day 39 creates the recruiter report.
"""
from __future__ import annotations
import json
from pathlib import Path
from src.question_bank_adapter import QuestionBankAdapter
from src.follow_up_engine import FollowUpEngine
from src.communication_scoring import CommunicationScoringModel
from src.behavioral_signal_analyzer import BehavioralSignalAnalyzer
from src.hr_interview_scoring import HRInterviewScoringEngine
from src.logical_reasoning_scorer import LogicalReasoningScorer
from src.scenario_evaluator import ScenarioEvaluator
from src.interview_summary_generator import InterviewSummaryGenerator
from src.report_renderer import render_markdown

class IntegratedInterviewPipeline:
    def __init__(self, root=None):
        self.root=Path(root) if root else Path(__file__).resolve().parents[1]
        self.question_bank=QuestionBankAdapter(self.root/"data/hr_interview_question_bank.json")
        self.followup=FollowUpEngine(max_follow_ups=2)
        self.communication=CommunicationScoringModel()
        self.behavioral=BehavioralSignalAnalyzer()
        self.hr_scoring=HRInterviewScoringEngine()
        self.logical=LogicalReasoningScorer(self.root/"config/aptitude_scoring_weights.json")
        self.scenario=ScenarioEvaluator()
        self.summary=InterviewSummaryGenerator(self.root/"config/interview_summary_config.json")

    def process(self, session):
        candidate=session.get("candidate",{})
        cid=candidate.get("candidate_id")
        if not cid: raise ValueError("candidate.candidate_id is required")
        selected=self.question_bank.select(
            session.get("role_family","ALL"),
            session.get("experience_band","ALL"),
            session.get("question_limit",5)
        )
        responses=session.get("responses",[])
        if not responses: raise ValueError("At least one response is required")
        by_id={r["question_id"]:r for r in responses}
        question_results=[]; followup_results=[]; transcripts=[]; comm_scores=[]; behavior_results=[]
        hr_inputs=[]
        for q in selected:
            r=by_id.get(q["question_id"])
            if not r: continue
            transcript=r.get("transcript","")
            transcripts.append(transcript)
            comm=self.communication.score(transcript, q.get("question_text","")).to_dict()
            comm_scores.append(comm)
            behavior=self.behavioral.analyze(
                transcript,
                word_timestamps=r.get("word_timestamps"),
                related_statements=r.get("related_statements"),
                response_evidence=r.get("response_evidence")
            ).to_dict()
            behavior_results.append(behavior)
            # Day 34 dynamic follow-up decision. The caller can present the
            # suggested prompt, collect the answer, and submit it as another turn.
            state=self.followup.new_state(session.get("interview_id",cid),q["question_id"],q["question_text"])
            decision=self.followup.evaluate(state,transcript)
            followup_results.append({
                "question_id":q["question_id"],
                "decision":decision.to_dict(),
                "state":state.to_dict()
            })
            hr_inputs.append({
                "question_id":q["question_id"],
                "answer_relevance":r.get("answer_relevance_score"),
                "communication_score":comm["overall_score"],
                "confidence_evidence":r.get("confidence_evidence",r.get("response_evidence")),
                "consistency_score":r.get("consistency_score"),
                "answer_relevance_note":r.get("answer_relevance_note"),
                "consistency_note":r.get("consistency_note"),
                "communication_source":"Day 35 CommunicationScoringModel"
            })
            question_results.append({
                "question_id":q["question_id"],
                "question_text":q["question_text"],
                "transcript":transcript,
                "communication":comm,
                "behavioral_signals":behavior,
                "follow_up":decision.to_dict()
            })

        if not hr_inputs: raise ValueError("No response matched selected Day 33 questions")
        hr_report=self.hr_scoring.score_interview(cid,session.get("interview_id",cid),hr_inputs).to_dict()

        aptitude_input=session.get("aptitude",{})
        logical_result=None; scenario_result=None
        if aptitude_input.get("logical_ratings"):
            logical_result=self.logical.score(aptitude_input["logical_ratings"],aptitude_input.get("logical_question_id"))
        if aptitude_input.get("scenario_ratings"):
            scenario_result=self.scenario.evaluate(aptitude_input["scenario_ratings"],aptitude_input.get("scenario_id"))

        logical_score=logical_result["score"] if logical_result else None
        scenario_score=scenario_result["score"] if scenario_result else None
        hr_score=hr_report["overall_score"]
        # Communication summary aggregates actual Day 35 outputs.
        communication_average=round(sum(x["overall_score"] for x in comm_scores)/len(comm_scores),2) if comm_scores else None
        all_flags=[]
        for idx,b in enumerate(behavior_results):
            for flag in b.get("contradiction_flags",[]):
                all_flags.append({"question_id":question_results[idx]["question_id"],**flag})
        strengths=list(session.get("strengths",[]))
        development=list(session.get("development_areas",[]))
        risk_flags=list(session.get("risk_flags",[]))
        if all_flags:
            risk_flags.append(f"{len(all_flags)} possible transcript contradiction flag(s) require human clarification")
        if any(x["decision"].get("eligible") for x in followup_results):
            development.append("One or more answers were routed for a dynamic follow-up to gather additional evidence")
        consistency_checks=[
            {"status":"possible_inconsistency","description":f"Possible polarity conflict in {f['question_id']}",
             "evidence":f.get("review_note","See transcript statements")}
            for f in all_flags
        ]
        summary_input={
            "candidate":candidate,
            "communication":{"overall_score":communication_average,"summary":"Average transcript-based Day 35 communication score across answered questions."},
            "behavioral_signals":{"summary":f"Analyzed {len(behavior_results)} responses; observations are descriptive only.",
                                  "notable_observations":[f"Question {q['question_id']}: {q['behavioral_signals']['hesitation_markers']['repeated_word_count']} repeated-word types, {q['behavioral_signals']['hesitation_markers']['uncertainty_phrase_count']} uncertainty phrases, {q['behavioral_signals']['hesitation_markers']['long_pause_count']} long pauses." for q in question_results]},
            "hr_interview":{"overall_score":hr_score,"summary":"Day 37 weighted score across answered HR questions.","interpretation":hr_report["rating_label"]},
            "aptitude":{"logical_reasoning_score":logical_score,"situational_judgement_score":scenario_score,
                        "summary":"Day 38 rubric scores; missing rubric inputs remain unavailable."},
            "strengths":strengths,
            "development_areas":development,
            "job_related_work_indicators":session.get("job_related_work_indicators",[]),
            "risk_flags":risk_flags,
            "consistency_checks":consistency_checks,
            "evidence_and_limitations":[
                "Day 35 communication scores are transcript-only heuristic proxies.",
                "Day 36 signals are observable text/timestamp patterns, not psychological or honesty assessments.",
                "Day 37 answer relevance and consistency scores are supplied rubric inputs.",
                "Day 38 aptitude scores require explicit rubric ratings.",
                "A human recruiter must review source evidence and make the final decision."
            ]
        }
        summary_report=self.summary.generate(summary_input)
        return {
            "pipeline_version":"days33-39-integrated-prototype-1.0",
            "candidate":candidate,
            "selected_questions":[{"question_id":q["question_id"],"question_text":q["question_text"]} for q in selected],
            "processed_question_count":len(question_results),
            "question_results":question_results,
            "day34_follow_up_decisions":followup_results,
            "day37_hr_interview_report":hr_report,
            "day38_aptitude":{"logical_reasoning":logical_result,"situational_judgement":scenario_result,
                              "overall_aptitude_score":round((logical_score+scenario_score)/2,2) if logical_score is not None and scenario_score is not None else None},
            "day39_recruiter_summary":summary_report,
            "day39_recruiter_markdown":render_markdown(summary_report),
            "human_review_required":True
        }
