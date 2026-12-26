from dotenv import load_dotenv; load_dotenv()
from agent import get_prompt
from tavily import TavilyClient
import os

client = TavilyClient(api_key=os.getenv('TAVILY_API_KEY'))

questions = ['What is quantum computing?', 'How does quantum computing affect cryptography?']
raw_results = []
for q in questions:
    search_res = client.search(q, search_depth='basic')
    clean_text = ''
    if isinstance(search_res, dict) and 'results' in search_res:
        items = search_res['results'][:3]
        for item in items:
            content = item.get('content', '')[:800]
            clean_text += f"- {item.get('title', 'Unknown')}: {content}\n"
    raw_results.append(f"Query: {q}\nResults:\n{clean_text}")

combined = "\n\n".join(raw_results)
prompt = get_prompt('research')
total = len(prompt) + len(combined)
print(f"Prompt chars: {len(prompt)}")
print(f"Combined Tavily chars: {len(combined)}")
print(f"Total payload chars: {total}")
print(f"Estimated tokens (chars/4): ~{total//4}")
print("--- First 500 chars of combined ---")
print(combined[:500])
