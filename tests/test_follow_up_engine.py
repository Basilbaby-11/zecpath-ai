import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.follow_up_engine import FollowUpEngine, ConversationState, Trigger, NextAction

def test_vague_answer_clarification():
    e=FollowUpEngine(); s=e.new_state("s","q","What are your strengths?")
    d=e.evaluate(s,"I am good at everything.")
    assert d.eligible and d.trigger==Trigger.CLARIFICATION

def test_short_answer_example_prompt():
    e=FollowUpEngine(); s=e.new_state("s","q","Describe a project.")
    d=e.evaluate(s,"I made a project.")
    assert d.eligible and d.trigger==Trigger.EXAMPLE_BASED

def test_detailed_answer_scenario_prompt():
    e=FollowUpEngine(); s=e.new_state("s","q","Describe a project.")
    a=("In my final year project I designed and developed a document classifier. "
       "I analysed the requirements, implemented the model, tested several approaches, "
       "and improved the validation result after fixing preprocessing errors.")
    d=e.evaluate(s,a)
    assert d.eligible and d.trigger==Trigger.SCENARIO_BASED

def test_follow_up_limit_and_state_restore():
    e=FollowUpEngine(); s=e.new_state("s","q","Describe a project.")
    d1=e.evaluate(s,"I made a project."); e.record_follow_up(s,d1)
    restored=ConversationState.from_dict(s.to_dict())
    assert restored.follow_up_count==1
    d2=e.evaluate(restored,"It was about data."); e.record_follow_up(restored,d2)
    d3=e.evaluate(restored,"I worked on it.")
    assert not d3.eligible and d3.next_action==NextAction.MARK_INSUFFICIENT_EVIDENCE

def test_sufficient_answer_proceeds_to_evaluation():
    e=FollowUpEngine(); s=e.new_state("s","q","What are your goals?")
    a=("My goal is to become a reliable software engineer. I planned a learning roadmap, "
       "completed two projects, practised testing, and tracked progress every week. "
       "As a result, I improved my debugging speed and delivered both projects on time.")
    d=e.evaluate(s,a)
    assert d.eligible and d.trigger==Trigger.SCENARIO_BASED
