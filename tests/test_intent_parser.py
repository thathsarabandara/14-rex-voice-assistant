from app.ai.intent_parser import IntentParser
from app.schemas.intent import IntentCategory

def test_intent_parsing():
    parser = IntentParser()
    
    # Simple simple
    res = parser.parse("stop the robot now")
    assert res.intent == IntentCategory.STOP_ROBOT
    
    # Navigation goal
    res = parser.parse("navigate to the chair please")
    assert res.intent == IntentCategory.NAVIGATE_TO_OBJECT
    
    # Unknown
    res = parser.parse("tell me a joke")
    assert res.intent == IntentCategory.UNKNOWN
