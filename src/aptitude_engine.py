import json, random
from pathlib import Path
class AptitudeEngine:
    def __init__(self, question_bank_path):
        self.path=Path(question_bank_path)
        self.bank=json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(self.bank,list) or not self.bank: raise ValueError("Question bank must be a non-empty list")
        ids=set()
        for q in self.bank:
            if not {"id","type","category","difficulty","question","ideal_answer_points"} <= q.keys(): raise ValueError("Question is missing required fields")
            if q["id"] in ids: raise ValueError("Duplicate question id")
            ids.add(q["id"])
    def get_questions(self,count=5,question_type=None,difficulty=None,seed=None):
        if count<1: raise ValueError("count must be at least 1")
        pool=[q for q in self.bank if (question_type is None or q["type"]==question_type) and (difficulty is None or q["difficulty"]==difficulty)]
        return random.Random(seed).sample(pool,min(count,len(pool))) if pool else []
    def get_question_by_id(self,question_id):
        return next((dict(q) for q in self.bank if q["id"]==question_id),None)
