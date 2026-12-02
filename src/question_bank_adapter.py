"""Day 33 question-bank adapter.

The Day 33 archive contains the approved JSON question bank and configuration,
but no executable question-selection source module. This adapter provides
filtering over that existing bank without changing its question content.
"""
import json
from pathlib import Path
class QuestionBankAdapter:
    def __init__(self, bank_path):
        self.bank=json.loads(Path(bank_path).read_text(encoding="utf-8"))
        if isinstance(self.bank,dict):
            self.questions=self.bank.get("questions",[])
        else:
            self.questions=self.bank
        if not isinstance(self.questions,list) or not self.questions:
            raise ValueError("Day 33 question bank is empty or unsupported")
        ids=[q.get("question_id") for q in self.questions]
        if None in ids or len(ids)!=len(set(ids)):
            raise ValueError("Question IDs must be present and unique")
    def select(self, role_family="ALL", experience_band="ALL", limit=5):
        if limit<1: raise ValueError("limit must be positive")
        role_family=role_family.upper(); experience_band=experience_band.upper()
        matches=[]
        for q in self.questions:
            role=q.get("role_family","ALL").upper()
            exp=q.get("experience_band","ALL").upper()
            if role in ("ALL",role_family) and exp in ("ALL",experience_band) and q.get("status","APPROVED")=="APPROVED":
                matches.append(dict(q))
        return matches[:limit]
