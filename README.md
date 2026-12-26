# MultiAgent-ResearchHub

A multi-agent AI research assistant where specialized agents collaborate to produce a structured research report — running **100% locally** using [Ollama](https://ollama.com). No cloud API keys or quotas needed for the LLM.

## Agent Flow

```
Supervisor → Research → Analysis → Writer ⇄ Critic (up to 2 revisions)
```

| Agent | Role |
|-------|------|
| **Supervisor** | Breaks the topic into focused sub-questions |
| **Research** | Searches the web via Tavily (or falls back gracefully) |
| **Analysis** | Synthesizes findings into insights |
| **Writer** | Drafts a structured markdown report |
| **Critic** | Reviews and approves or requests revisions |

## Setup

### 1. Install Ollama

Download from **https://ollama.com/download** and install it.

Then pull the default model (small, fast, CPU-friendly):
```bash
ollama pull llama3.2:3b
```

Start the Ollama server (it may already start automatically):
```bash
ollama serve
```

### 2. Clone & install Python dependencies

```bash
git clone <repo>
cd MultiAgent-ResearchHub
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` — the **only key you need** is Tavily (optional but recommended for real web search):
```env
TAVILY_API_KEY=tvly-dev-your_key_here
MOCK_MODE=false
```

If you skip Tavily, Research Agent will note "web search unavailable" and still produce a report using the LLM's built-in knowledge.

### 4. Verify setup

```bash
python test_ollama.py
```

### 5. Run

```bash
streamlit run app.py
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `llama3.2:3b` | Model to use (any pulled model works) |
| `TAVILY_API_KEY` | *(empty)* | Web search key (optional) |
| `MOCK_MODE` | `true` | Use mock responses (no Ollama needed) |

### Alternative models

| Model | Size | Notes |
|-------|------|-------|
| `llama3.2:3b` | ~2 GB | Default — fast on CPU |
| `phi3:mini` | ~2.3 GB | Good reasoning, similar speed |
| `llama3.1:8b` | ~4.7 GB | Better quality, needs more RAM |
| `mistral:7b` | ~4.1 GB | Strong general purpose |

Change by setting `OLLAMA_MODEL=phi3:mini` in `.env`.

## Debug logs

All LLM calls, Tavily responses, and errors are logged to `logs/debug_errors.log`.
