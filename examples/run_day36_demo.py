import json
from src.behavioral_signal_analyzer import BehavioralSignalAnalyzer
a=BehavioralSignalAnalyzer()
result=a.analyze(
 "I think we can contribute. I think the project was difficult, but we successfully improved the result.",
 word_timestamps=[{"word":"I","start":0,"end":.2},{"word":"think","start":.3,"end":.6},
                  {"word":"we","start":3.0,"end":3.2}],
 related_statements=["I can work remotely.","I cannot work remotely."],
 response_evidence={"relevant":True,"specific_example":True,"action_described":True,"outcome_described":False})
print(json.dumps(result.to_dict(),indent=2))
