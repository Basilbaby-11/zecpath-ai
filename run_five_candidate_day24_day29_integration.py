import json, re
from pathlib import Path
from intent_engine.answer_understanding import AnswerUnderstandingEngine
from screening_scoring.scoring_engine import ScreeningScoringEngine
from confidence_analysis.analysis_engine import ConfidenceSignalAnalyzer
from screening_reports.report_generator import ScreeningReportBuilder
from conversation_flow.state_machine import ConversationSession, ConversationState
from conversation_flow.flow_controller import ConversationFlowController

BASE = Path(__file__).resolve().parent
INPUT = BASE / "reports" / "FIVE_CANDIDATE_AUDIO_RESULTS.json"
OUT = BASE / "reports" / "five_candidate_integration"
OUT.mkdir(parents=True, exist_ok=True)

QUESTIONS = [
 ("INTRO_001", "Could you briefly introduce yourself and tell me what interests you about this role?", "INTRODUCTION", r"(?i)(?=my highest completed qualification|my highest qualification)"),
 ("EDU_001", "What is your highest completed educational qualification, and what was your field of study?", "EDUCATION", r"(?i)(?=i am a fresher|i do not have full-time|i have no full-time|in my current role)"),
 ("EXP_001", "How much relevant professional, internship or project experience do you have? Please distinguish employment, internships and academic or personal projects.", "EXPERIENCE", r"(?i)(?=my most relevant project|one project was|one was a basic|i have done one small college project|in my current role)"),
 ("AI_ENGINEER_SKILL_001", "Can you describe an AI or machine-learning model you have built, including the problem, data, approach and how you evaluated it?", "SKILLS", r"(?i)(?=for machine learning|i have mainly used python|i have used linear regression|i know a little python|i have used classification models)"),
 ("AI_ENGINEER_SKILL_002", "Which machine-learning or deep-learning methods have you used, and how did you decide which method was appropriate?", "SKILLS", r"(?i)(?=after deployment|for monitoring a model|for production monitoring)"),
 ("AI_ENGINEER_SKILL_003", "How would you monitor an AI model after deployment and identify data drift or a drop in performance?", "SKILLS", r"(?i)(?=i am currently based|i live in|i am based in)"),
 ("LOC_001", "Which city are you currently based in, and are you able to work from the job's stated location and work arrangement?", "LOCATION", r"(?i)(?=i am authorized to work)"),
 ("LOC_002", "Are you legally authorised to work in the country where this role is based, or would you require employer-sponsored work authorisation?", "LOCATION", r"(?i)(?=my expected compensation|my salary expectation|as a fresher, i expect)"),
 ("SAL_001", "What is your expected salary or compensation range for this position?", "SALARY", r"(?i)(?=i can join|i would need|my notice period)"),
 ("NOTICE_001", "What is your current notice period, and what is the earliest date you could join if selected?", "NOTICE_PERIOD", r"(?i)(?=thank you)")
]

def split_answers(text):
    # Candidate responses are monologues. Split at explicit answer-topic transitions.
    patterns = [
      ("EDU_001", r"(?i)(?=my highest completed qualification|my highest qualification)"),
      ("EXP_001", r"(?i)(?=i am a fresher|i do not have full-time|i have no full-time|in my current role)"),
      ("AI_ENGINEER_SKILL_001", r"(?i)(?=my most relevant project|one project was|one project involved|one was a basic|i have done one small college project)"),
      ("AI_ENGINEER_SKILL_002", r"(?i)(?=for machine learning|i have mainly used python|i have used linear regression|i know a little python|i have used classification models)"),
      ("AI_ENGINEER_SKILL_003", r"(?i)(?=after deployment|for monitoring a model|for production monitoring)"),
      ("LOC_001", r"(?i)(?=i am currently based|i live in|i am based in)"),
      ("LOC_002", r"(?i)(?=i am authorized to work)"),
      ("SAL_001", r"(?i)(?=my expected compensation|my salary expectation|as a fresher, i expect)"),
      ("NOTICE_001", r"(?i)(?=i can join|i would need|my notice period)"),
      ("END", r"(?i)(?=thank you)")
    ]
    # Find first occurrence for each transition, in order, and preserve gaps as previous section.
    positions=[]
    for qid,pat in patterns:
        m=re.search(pat,text)
        if m: positions.append((m.start(),qid))
    positions=sorted(set(positions))
    # intro begins after consent sentence if present
    start=0
    consent=re.search(r"(?i)(?:application\.|job application\.)\s*",text)
    if consent and consent.start()<150: start=consent.end()
    else:
        simple_consent=re.match(r"(?i)yes,\s*i\s+(?:agree|consent)[^.]*\.\s*",text)
        if simple_consent: start=simple_consent.end()
    chunks={}
    boundaries=[(start,"INTRO_001")]+[(p,q) for p,q in positions]
    # Deduplicate same-position markers; later qid wins only if same position
    clean=[]
    for p,q in boundaries:
        if clean and p==clean[-1][0]: clean[-1]=(p,q)
        else: clean.append((p,q))
    # If first marker is intro transition, start intro at start
    if not clean or clean[0][0]!=start: clean.insert(0,(start,"INTRO_001"))
    for i,(p,qid) in enumerate(clean):
        end=clean[i+1][0] if i+1<len(clean) else len(text)
        chunks[qid]=text[p:end].strip(" .")
    return chunks

def main():
    data=json.loads(INPUT.read_text(encoding="utf-8"))
    understanding=AnswerUnderstandingEngine()
    scorer=ScreeningScoringEngine()
    analyzer=ConfidenceSignalAnalyzer()
    report_builder=ScreeningReportBuilder()
    summary=[]
    for item in data:
        cid=Path(item["candidate"]).stem
        candidate_dir=OUT/cid
        candidate_dir.mkdir(parents=True,exist_ok=True)
        if item.get("status")!="success":
            summary.append({"candidate_id":cid,"status":"STT_FAILED"})
            continue
        transcript=item.get("transcript","")
        chunks=split_answers(transcript)
        day25=[]
        for qid,qtext,category,_ in QUESTIONS:
            answer=chunks.get(qid,"")
            if not answer: continue
            result=understanding.understand(answer,qtext,transcript_metadata={
                "question_id":qid,"text":answer,"speaker":"candidate",
                "sequence_no":len(day25)+1,"language":item.get("language","en")
            })
            day25.append({
                "question_id":qid,"question":qtext,"category":category,
                "answer":answer,"status":"success",
                "stt_result":{"text":answer,"segments":[],"confidence_score":None},
                "understanding_result":result
            })
        (candidate_dir/"day25_answer_understanding.json").write_text(
            json.dumps(day25,indent=2,ensure_ascii=False),encoding="utf-8")
        # Only job-related education, experience and technical skill responses enter competence scoring.
        score_records=[r for r in day25 if r["category"] in {"EDUCATION","EXPERIENCE","SKILLS"}]
        day26=scorer.score_screening(score_records,candidate_id=cid)
        (candidate_dir/"day26_screening_score.json").write_text(
            json.dumps(day26,indent=2,ensure_ascii=False),encoding="utf-8")
        # Day 27 descriptive transcript signals. Not used as a hiring score.
        day27_record={"status":"success","audio_file":item["candidate"],
            "stt_result":{"text":transcript,"segments":item.get("segments",[])}}
        day27=analyzer.analyze_screening([day27_record],candidate_id=cid,
                                         screening_session_id=f"{cid}_session")
        (candidate_dir/"day27_behavior_analysis.json").write_text(
            json.dumps(day27,indent=2,ensure_ascii=False),encoding="utf-8")
        day28=report_builder.build(day25,day26,day27,candidate_id=cid,
                                   candidate_name=None,role_title="AI Engineer")
        (candidate_dir/"day28_recruiter_report.json").write_text(
            json.dumps(day28,indent=2,ensure_ascii=False),encoding="utf-8")
        # Replay accepted answer turns through the Day 29 state machine.
        session=ConversationSession(candidate_id=cid,session_id=f"{cid}_session")
        flow=ConversationFlowController(session)
        flow.start(); flow.greeting_completed()
        for record in day25:
            flow.ask_question(record["question"])
            flow.handle_response(record["answer"],question_id=record["question_id"],is_valid=True)
        flow.complete()
        day29={"candidate_id":cid,"state":session.state.value,
               "question_count":len(day25),"accepted_answer_count":len(session.accepted_answers),
               "event_history":session.event_history,
               "note":"Offline replay of the recorded monologue; not a live voice call or real-time conversation."}
        (candidate_dir/"day29_conversation_state.json").write_text(
            json.dumps(day29,indent=2,ensure_ascii=False),encoding="utf-8")
        summary.append({
            "candidate_id":cid,"status":"INTEGRATED",
            "day25_answers_detected":len(day25),
            "day26_screening_score":day26.get("screening_score"),
            "day26_status":day26.get("status"),
            "day26_scored_questions":day26.get("scored_question_count"),
            "day27_analysis_available":bool(day27),
            "day29_final_state":session.state.value,
            "review_required":day26.get("human_review_required",True)
        })
    (OUT/"FIVE_CANDIDATE_INTEGRATION_SUMMARY.json").write_text(
        json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
