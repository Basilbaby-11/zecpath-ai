from src.follow_up_engine import FollowUpEngine
engine=FollowUpEngine(max_follow_ups=2)
state=engine.new_state("demo-001","HR-TW-ALL-001",
                       "Tell me about a time you worked with others.")
decision=engine.evaluate(state,"I am a good team player.")
print(decision.to_dict())
if decision.eligible:
    print("Ask candidate:",decision.suggested_prompt)
    engine.record_follow_up(state,decision)  # after it is presented
print("State:",state.to_dict())
