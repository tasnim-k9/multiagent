import os
from dotenv import load_dotenv

load_dotenv()

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

# Local Ollama settings — no API key needed
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

AGENT_CONFIG = {
    "supervisor": {
        "temperature": 0.2,
        "max_tokens": 250,
    },
    "research": {
        "temperature": 0.2,
        "max_tokens": 600,
    },
    "analysis": {
        "temperature": 0.2,
        "max_tokens": 500,
    },
    "writer": {
        "temperature": 0.3,
        "max_tokens": 1500,
    },
    "critic": {
        "temperature": 0.1,
        "max_tokens": 150,
    }
}
