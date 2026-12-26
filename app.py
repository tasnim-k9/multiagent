import streamlit as st
import os
import uuid
import time
from agent import app as agent_app, AgentState, write_debug_log
from config import MOCK_MODE, OLLAMA_MODEL
from pdf_generator import generate_pdf_report

# Must be the first Streamlit command
st.set_page_config(
    page_title="NexusResearch | Autonomous Multi-Agent Intelligence Hub",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Modern Glassmorphic CSS Design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --primary-gradient: linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #EC4899 100%);
        --card-gradient: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%);
        --accent-glow: rgba(99, 102, 241, 0.25);
        --border-glass: rgba(255, 255, 255, 0.08);
        --text-main: #F8FAFC;
        --text-sub: #94A3B8;
        --bg-main: #0B0F17;
    }

    * {
        font-family: 'Outfit', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at 10% 20%, rgba(99, 102, 241, 0.08) 0%, transparent 40%),
                    radial-gradient(circle at 90% 80%, rgba(236, 72, 153, 0.06) 0%, transparent 40%),
                    #0B0F17;
        color: var(--text-main);
    }

    /* Hero Banner */
    .hero-container {
        padding: 30px;
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.9) 100%);
        border: 1px solid var(--border-glass);
        border-radius: 20px;
        backdrop-filter: blur(16px);
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
        margin-bottom: 25px;
        position: relative;
        overflow: hidden;
    }

    .hero-title {
        font-size: 2.4rem;
        font-weight: 800;
        background: var(--primary-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 6px;
        letter-spacing: -0.5px;
    }

    .hero-subtitle {
        font-size: 1.05rem;
        color: var(--text-sub);
        font-weight: 400;
        line-height: 1.5;
    }

    /* Status Pills */
    .badge-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 14px;
        border-radius: 9999px;
        font-size: 0.82rem;
        font-weight: 600;
        letter-spacing: 0.3px;
        text-transform: uppercase;
    }
    .badge-live {
        background: rgba(16, 185, 129, 0.15);
        color: #34D399;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    .badge-mock {
        background: rgba(245, 158, 11, 0.15);
        color: #FBBF24;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }

    /* Agent Cards */
    .agent-card-wrapper {
        background: var(--card-gradient);
        border: 1px solid var(--border-glass);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px -6px rgba(0,0,0,0.4);
        transition: all 0.3s ease;
        position: relative;
    }
    .agent-card-wrapper:hover {
        border-color: rgba(99, 102, 241, 0.4);
        box-shadow: 0 12px 30px -4px var(--accent-glow);
        transform: translateY(-2px);
    }

    .agent-header-flex {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
    }

    .agent-title-box {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .agent-avatar {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.05);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.4rem;
        border: 1px solid var(--border-glass);
    }

    .agent-role-name {
        font-size: 1.15rem;
        font-weight: 700;
        color: #FFFFFF;
    }

    .agent-status-badge {
        font-size: 0.8rem;
        padding: 4px 10px;
        border-radius: 6px;
        background: rgba(99, 102, 241, 0.12);
        color: #A5B4FC;
        border: 1px solid rgba(99, 102, 241, 0.25);
        font-weight: 500;
    }

    .agent-output-box {
        background: rgba(10, 15, 26, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 14px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.88rem;
        color: #CBD5E1;
        line-height: 1.6;
        white-space: pre-wrap;
        max-height: 250px;
        overflow-y: auto;
    }

    /* Final Report Card */
    .report-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.85) 0%, rgba(15, 23, 42, 0.95) 100%);
        border: 1px solid rgba(99, 102, 241, 0.35);
        border-radius: 20px;
        padding: 30px;
        box-shadow: 0 16px 40px -10px rgba(0,0,0,0.6);
        margin-top: 25px;
    }

    /* Metric stat pills in sidebar */
    .stat-box {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid var(--border-glass);
        border-radius: 12px;
        padding: 14px;
        margin-bottom: 12px;
    }
    .stat-label {
        color: var(--text-sub);
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .stat-val {
        color: #FFFFFF;
        font-size: 1.3rem;
        font-weight: 700;
        margin-top: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ── Sidebar Configuration & Metrics ──────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Multi-Agent Architecture")
    
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-label">Execution Mode</div>
        <div class="stat-val">{f'<span class="badge-pill badge-mock">🟡 Mock Mode</span>' if MOCK_MODE else '<span class="badge-pill badge-live">🟢 Live Web + Ollama</span>'}</div>
    </div>
    <div class="stat-box">
        <div class="stat-label">Local Neural Engine</div>
        <div class="stat-val" style="font-size:1.1rem; color:#818CF8;">⚡ {OLLAMA_MODEL}</div>
    </div>
    <div class="stat-box">
        <div class="stat-label">Web Grounding</div>
        <div class="stat-val" style="font-size:1.1rem; color:#38BDF8;">🌐 Tavily Live Search</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("#### 🤖 Agent Specializations")
    st.markdown("""
    - **👨‍💼 Supervisor:** Intent parsing & query decomposition
    - **🔍 Research:** Parallel web grounding & fact synthesis
    - **📊 Analysis:** Dimensional gap & comparative extraction
    - **✍️ Writer:** Markdown reports, tables & Mermaid diagrams
    - **🧐 Critic:** Accuracy verification & quality gate
    """)
    st.markdown("---")
    st.caption("NexusResearch Engine v2.5 | Autonomous Multi-Agent Intelligence")

# ── Hero Banner ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-container">
    <div class="hero-title">⚡ NexusResearch Hub</div>
    <div class="hero-subtitle">
        Autonomous multi-agent research pipeline powered by local LLMs, parallel web grounding, comparative tabular synthesis, and automated PDF dossier generation.
    </div>
</div>
""", unsafe_allow_html=True)

# ── Input Area ───────────────────────────────────────────────────────────────
col1, col2 = st.columns([4, 1])

with col1:
    topic = st.text_input(
        "Research Topic or Strategic Inquiry:",
        placeholder="e.g. Comparative Analysis of Solid-State vs Lithium-Ion Batteries in 2026",
        label_visibility="collapsed"
    )

with col2:
    start_btn = st.button("🚀 Start Research", use_container_width=True, type="primary")

# ── Execution Logic ──────────────────────────────────────────────────────────
if start_btn:
    if not topic.strip():
        st.warning("⚠️ Please provide a research topic before starting.")
    else:
        run_id = str(uuid.uuid4())[:8]
        log_dir = os.path.join(os.path.dirname(__file__), "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, f"run_{run_id}.json")
        
        initial_state: AgentState = {
            "topic": topic,
            "sub_questions": [],
            "research_data": "",
            "analysis": "",
            "draft": "",
            "feedback": "",
            "revision_count": 0,
            "call_count": 0,
            "log_file": log_file,
            "logs": [],
            "status": "Initializing pipeline..."
        }
        
        st.markdown("### 📡 Agent Workflow Timeline")
        
        counter_placeholder = st.empty()
        timeline_container = st.container()
        
        icons = {
            "supervisor": "👨‍💼",
            "research": "🔍",
            "analysis": "📊",
            "writer": "✍️",
            "critic": "🧐"
        }
        
        role_names = {
            "supervisor": "Supervisor Agent",
            "research": "Research Agent (Tavily Grounded)",
            "analysis": "Analysis Agent",
            "writer": "Writer Agent (Report Synthesis)",
            "critic": "Critic & Verification Agent"
        }

        final_draft = ""
        accumulated_state = dict(initial_state)
        
        progress_bar = st.progress(0.0)
        step_index = 0
        total_steps = 5

        for s in agent_app.stream(initial_state, stream_mode="updates"):
            for node_name, state_update in s.items():
                accumulated_state.update(state_update)
                step_index += 1
                progress_bar.progress(min(step_index / total_steps, 1.0))
                
                if "draft" in state_update and state_update["draft"]:
                    final_draft = state_update["draft"]
                    
                call_count = accumulated_state.get("call_count", 0)
                counter_placeholder.markdown(f"""
                <div style="display:flex; gap:12px; margin-bottom:15px;">
                    <span class="badge-pill badge-live">🔄 Active Step: {node_name.capitalize()}</span>
                    <span class="badge-pill badge-mock">📊 Multi-Agent Calls: {call_count} / 15</span>
                </div>
                """, unsafe_allow_html=True)
                
                with timeline_container:
                    icon = icons.get(node_name, "🤖")
                    title = role_names.get(node_name, f"{node_name.capitalize()} Agent")
                    status = accumulated_state.get("status", "Completed")
                    
                    content = ""
                    if node_name == "supervisor":
                        content = "\n".join(accumulated_state.get("sub_questions", []))
                    elif node_name == "research":
                        content = accumulated_state.get("research_data", "")
                    elif node_name == "analysis":
                        content = accumulated_state.get("analysis", "")
                    elif node_name == "writer":
                        content = accumulated_state.get("draft", "")
                    elif node_name == "critic":
                        content = accumulated_state.get("feedback", "")
                    
                    st.markdown(f"""
                    <div class="agent-card-wrapper">
                        <div class="agent-header-flex">
                            <div class="agent-title-box">
                                <div class="agent-avatar">{icon}</div>
                                <div class="agent-role-name">{title}</div>
                            </div>
                            <div class="agent-status-badge">{status}</div>
                        </div>
                        <div class="agent-output-box">{content if content else '<em>Agent output generated.</em>'}</div>
                    </div>
                    """, unsafe_allow_html=True)

        progress_bar.progress(1.0)
        st.balloons()
        
        # ── Final Report Presentation ─────────────────────────────────────────
        if not final_draft:
            final_draft = accumulated_state.get("draft", "No draft produced.")
            
        st.markdown("---")
        st.markdown("## 📑 Comprehensive Intelligence Dossier")
        
        report_col, download_col = st.columns([3, 1])
        with report_col:
            st.markdown(f"**Topic:** {topic}")
        with download_col:
            try:
                pdf_bytes = generate_pdf_report(topic, final_draft)
                st.download_button(
                    label="📥 Download PDF Dossier",
                    data=pdf_bytes,
                    file_name=f"Research_Report_{run_id}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary"
                )
            except Exception as e:
                st.error(f"PDF generation error: {e}")

        st.markdown(final_draft)
        st.caption(f"Audit log stored: `logs/run_{run_id}.json`")


