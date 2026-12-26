"""
test_ollama.py — Verify that Ollama is running and the configured model responds.
Run: python test_ollama.py
"""
import requests
import sys
from dotenv import load_dotenv
load_dotenv()

from config import OLLAMA_BASE_URL, OLLAMA_MODEL, MOCK_MODE

print(f"MOCK_MODE: {MOCK_MODE}")
print(f"Ollama URL: {OLLAMA_BASE_URL}")
print(f"Model: {OLLAMA_MODEL}")
print()

# 1. Check Ollama is reachable
print("Step 1: Checking Ollama server is reachable...")
try:
    r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
    r.raise_for_status()
    available_models = [m["name"] for m in r.json().get("models", [])]
    print(f"  ✅ Ollama is running. Available models: {available_models}")
except requests.exceptions.ConnectionError:
    print(f"  ❌ Cannot connect to Ollama at {OLLAMA_BASE_URL}")
    print("     Fix: Open a terminal and run:  ollama serve")
    sys.exit(1)
except Exception as e:
    print(f"  ❌ Unexpected error: {e}")
    sys.exit(1)

# 2. Check that the configured model is pulled
print(f"\nStep 2: Checking model '{OLLAMA_MODEL}' is available...")
if not any(OLLAMA_MODEL in m for m in available_models):
    print(f"  ⚠️  Model '{OLLAMA_MODEL}' not found in pulled models.")
    print(f"     Fix: Run:  ollama pull {OLLAMA_MODEL}")
    print(f"     Then re-run this test.")
    sys.exit(1)
print(f"  ✅ Model '{OLLAMA_MODEL}' is available.")

# 3. Send a simple chat request
print(f"\nStep 3: Sending a test prompt to {OLLAMA_MODEL}...")
try:
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": [{"role": "user", "content": "Say 'Hello from Ollama!' and nothing else."}],
            "stream": False,
        },
        timeout=60,
    )
    resp.raise_for_status()
    content = resp.json()["message"]["content"]
    print(f"  ✅ Response received: {repr(content[:200])}")
except Exception as e:
    print(f"  ❌ Test prompt failed: {e}")
    sys.exit(1)

print("\n✅ All checks passed! You're ready to run: streamlit run app.py")
