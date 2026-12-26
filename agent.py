import os
import json
import time
import requests
from datetime import datetime
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
from config import MOCK_MODE, AGENT_CONFIG, TAVILY_API_KEY, OLLAMA_BASE_URL, OLLAMA_MODEL

# Initialize Tavily only if key is present
tavily_client = None
if TAVILY_API_KEY:
    try:
        from tavily import TavilyClient
        tavily_client = TavilyClient(api_key=TAVILY_API_KEY)
    except Exception as e:
        print(f"[Tavily] Failed to initialize: {e}. Web search will be unavailable.")

# ── State ────────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    topic: str
    sub_questions: List[str]
    research_data: str
    analysis: str
    draft: str
    feedback: str
    revision_count: int
    call_count: int
    log_file: str
    logs: List[Dict[str, Any]]
    status: str

# ── Helpers ──────────────────────────────────────────────────────────────────

def get_prompt(role: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "prompts", f"{role}.txt")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def write_debug_log(msg: str):
    log_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(log_dir, exist_ok=True)
    debug_path = os.path.join(log_dir, "debug_errors.log")
    with open(debug_path, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def log_step(state: AgentState, agent_name: str, input_data: Any, output_data: Any, duration: float):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "agent": agent_name,
        "duration_seconds": round(duration, 2),
        "input": str(input_data)[:500],
        "output": str(output_data)[:500],
    }
    state["logs"].append(log_entry)
    if state.get("log_file"):
        log_dir = os.path.dirname(state["log_file"])
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
        with open(state["log_file"], "w", encoding="utf-8") as f:
            json.dump(state["logs"], f, indent=2)

# ── LLM call via Ollama ───────────────────────────────────────────────────────

def call_llm(role: str, prompt: str, user_input: str) -> str:
    """Call local Ollama server. No API key, no rate limits, no quotas."""
    if MOCK_MODE:
        time.sleep(0.5)
        if role == "supervisor":
            return "1. What is the history?\n2. What are the key features?\n3. What is the future?"
        elif role == "research":
            return f"Mock research data based on: {user_input[:200]}"
        elif role == "analysis":
            return "Insights: The topic is very broad. Contradictions: None. Gaps: More specific data needed."
        elif role == "writer":
            return f"# Executive Summary\n\nThis is a mock draft about the topic.\n\n# Details\n\n{user_input[:300]}\n\n# Conclusion\n\nDone."
        elif role == "critic":
            return "APPROVED"
        return "Mock response"

    config = AGENT_CONFIG[role]
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": f"Context:\n{user_input}"},
    ]

    write_debug_log(f"[{role}] Calling Ollama model={OLLAMA_MODEL}, payload={len(prompt)+len(user_input)} chars")

    try:
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": config["temperature"],
                    "num_predict": config["max_tokens"],
                    "num_thread": 8,
                    "num_ctx": 4096,
                },
            },
            timeout=180,  # local models can be slow on first run
        )
        resp.raise_for_status()
        data = resp.json()
        content = data["message"]["content"]
        write_debug_log(f"[{role}] Ollama response: {len(content)} chars. First 200: {repr(content[:200])}")
        if not content or not content.strip():
            raise ValueError("Ollama returned an empty response")
        return content
    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to Ollama at http://localhost:11434. "
            "Make sure Ollama is running: open a terminal and run 'ollama serve'."
        )
    except Exception as e:
        write_debug_log(f"[{role}] Ollama error: {type(e).__name__}: {e}")
        raise

# ── Agent Nodes ───────────────────────────────────────────────────────────────

def supervisor_node(state: AgentState) -> AgentState:
    start = time.time()
    state["call_count"] += 1
    state["status"] = "Supervisor is breaking down the topic..."

    prompt = get_prompt("supervisor")
    result = call_llm("supervisor", prompt, state["topic"])

    questions = [q.strip() for q in result.split("\n") if q.strip() and (q.strip()[0].isdigit() or q.strip().startswith("-"))]
    if not questions:
        questions = [q.strip() for q in result.split("\n") if q.strip()]
    state["sub_questions"] = questions[:3]  # Focus on top 3 sub-questions for faster and deeper research

    log_step(state, "Supervisor", state["topic"], result, time.time() - start)
    return state


def research_node(state: AgentState) -> AgentState:
    start = time.time()
    state["call_count"] += 1
    state["status"] = "Researching sub-questions..."

    if MOCK_MODE:
        result = call_llm("research", "", str(state["sub_questions"]))
    else:
        from concurrent.futures import ThreadPoolExecutor

        def fetch_tavily(query):
            if tavily_client is None:
                return f"Query: {query}\nResults: Web search unavailable (no Tavily key)."
            try:
                search_res = tavily_client.search(query, search_depth="basic")
                clean_text = ""
                if isinstance(search_res, dict) and "results" in search_res:
                    for item in search_res["results"][:2]:
                        content = item.get("content", "")[:250]
                        clean_text += f"- [{item.get('title', 'Source')}]: {content}\n"
                else:
                    clean_text = str(search_res)[:500]
                return f"Query: {query}\nResults:\n{clean_text}"
            except Exception as e:
                write_debug_log(f"[Tavily ERROR] '{query[:60]}': {e}")
                return f"Query: {query}\nResults: Search failed. Using domain knowledge."

        with ThreadPoolExecutor(max_workers=3) as executor:
            raw_results = list(executor.map(fetch_tavily, state["sub_questions"][:3]))

        combined = "\n\n".join(raw_results)
        write_debug_log(f"[Research] Combined Tavily payload: {len(combined)} chars")

        prompt = get_prompt("research")
        result = call_llm("research", prompt, combined)

        write_debug_log(f"[Research] LLM result: {len(result)} chars. First 300: {repr(result[:300])}")

        if not result or not result.strip():
            raise RuntimeError("Research Agent LLM returned empty response. Stopping pipeline.")

    state["research_data"] = result
    log_step(state, "Research", state["sub_questions"], result, time.time() - start)
    return state


def analysis_node(state: AgentState) -> AgentState:
    start = time.time()
    state["call_count"] += 1
    state["status"] = "Analyzing research data..."

    if not state.get("research_data", "").strip():
        state["analysis"] = "Analysis skipped: no research data available."
        log_step(state, "Analysis", "", state["analysis"], time.time() - start)
        return state

    prompt = get_prompt("analysis")
    result = call_llm("analysis", prompt, state["research_data"])

    state["analysis"] = result
    log_step(state, "Analysis", state["research_data"], result, time.time() - start)
    return state


def writer_node(state: AgentState) -> AgentState:
    start = time.time()
    state["call_count"] += 1
    state["status"] = "Drafting report..."

    prompt = get_prompt("writer")
    context = f"Analysis:\n{state['analysis']}\n\nPrevious feedback:\n{state.get('feedback', 'None')}"
    result = call_llm("writer", prompt, context)

    state["draft"] = result
    log_step(state, "Writer", context, result, time.time() - start)
    return state


def critic_node(state: AgentState) -> AgentState:
    start = time.time()
    state["call_count"] += 1
    state["status"] = "Reviewing draft..."

    prompt = get_prompt("critic")
    result = call_llm("critic", prompt, state["draft"])

    state["feedback"] = result
    log_step(state, "Critic", state["draft"], result, time.time() - start)
    return state


def router(state: AgentState) -> str:
    if state["call_count"] >= 15:
        return "end"
    if "APPROVED" in state["feedback"].upper():
        return "end"
    if state["revision_count"] >= 2:
        return "end"
    state["revision_count"] += 1
    return "writer"

# ── Build Graph ───────────────────────────────────────────────────────────────

workflow = StateGraph(AgentState)

workflow.add_node("supervisor", supervisor_node)
workflow.add_node("research", research_node)
workflow.add_node("analysis", analysis_node)
workflow.add_node("writer", writer_node)
workflow.add_node("critic", critic_node)

workflow.set_entry_point("supervisor")
workflow.add_edge("supervisor", "research")
workflow.add_edge("research", "analysis")
workflow.add_edge("analysis", "writer")
workflow.add_edge("writer", "critic")
workflow.add_conditional_edges(
    "critic",
    router,
    {"writer": "writer", "end": END},
)

app = workflow.compile()
