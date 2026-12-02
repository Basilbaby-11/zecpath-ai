import json
from src.hr_interview_scoring import HRInterviewScoringEngine

questions=[
 {"question_id":"HR-001","answer_relevance":90,"communication_score":84,
  "confidence_evidence":{"relevant":True,"specific_example":True,"action_described":True,"outcome_described":True},
  "consistency_score":95,"answer_relevance_note":"Directly addressed the teamwork question."},
 {"question_id":"HR-002","answer_relevance":80,"communication_score":78,
  "confidence_evidence":{"relevant":True,"specific_example":True,"action_described":True,"outcome_described":False},
  "consistency_score":85,"answer_relevance_note":"Relevant example; outcome could be clearer."},
 {"question_id":"HR-003","answer_relevance":85,"communication_score":88,
  "confidence_evidence":{"relevant":True,"specific_example":True,"action_described":False,"outcome_described":True},
  "consistency_score":90,"answer_relevance_note":"Good alignment with the question."}
]
report=HRInterviewScoringEngine().score_interview("CAND-001","INT-001",questions)
print(report.to_json())
