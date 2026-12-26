from agent import app as agent_app

def run():
    initial_state = {
        "topic": "The future of space exploration",
        "sub_questions": [],
        "research_data": "",
        "analysis": "",
        "draft": "",
        "feedback": "",
        "revision_count": 0,
        "call_count": 0,
        "log_file": "logs/test.json",
        "logs": [],
        "status": ""
    }
    try:
        agent_app.invoke(initial_state)
    except Exception as e:
        print("Failed:", e)

if __name__ == "__main__":
    run()
