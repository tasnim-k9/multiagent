import pytest
from unittest.mock import patch
from agent import app as agent_app

@pytest.fixture(autouse=True)
def set_mock_mode():
    with patch("agent.MOCK_MODE", True):
        yield

def test_supervisor_agent():
    # Test just the supervisor node by itself
    # Wait, the app is compiled, we can invoke it.
    initial_state = {
        "topic": "Test topic",
        "sub_questions": [],
        "research_data": "",
        "analysis": "",
        "draft": "",
        "feedback": "",
        "revision_count": 0,
        "call_count": 0,
        "log_file": "",
        "logs": [],
        "status": ""
    }
    
    result = agent_app.invoke(initial_state)
    
    # In mock mode, supervisor generates a standard list
    assert "sub_questions" in result
    assert len(result["sub_questions"]) > 0
    assert result["call_count"] == 5 # Mock runs through all 5 nodes

def test_mock_flow_ends_on_approval():
    initial_state = {
        "topic": "Test topic",
        "sub_questions": [],
        "research_data": "",
        "analysis": "",
        "draft": "",
        "feedback": "",
        "revision_count": 0,
        "call_count": 0,
        "log_file": "",
        "logs": [],
        "status": ""
    }
    
    # Run the full graph
    result = agent_app.invoke(initial_state)
    
    # Critic should return APPROVED and loop should end
    assert "APPROVED" in result["feedback"]
    assert result["revision_count"] == 0
    assert result["call_count"] <= 15
