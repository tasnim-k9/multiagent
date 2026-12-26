import os
from groq import Groq
from config import MOCK_MODE, MODELS, GROQ_API_KEY

def test_api():
    print(f"MOCK_MODE: {MOCK_MODE}")
    if MOCK_MODE:
        print("Mock mode is enabled. Real API calls are skipped.")
        return

    print("Testing Groq API with the first fallback model...")
    if not GROQ_API_KEY:
        print("Error: GROQ_API_KEY is not set in the .env file.")
        return

    client = Groq(api_key=GROQ_API_KEY)
    
    # Try models to ensure at least one works
    for model_name in MODELS:
        print(f"Trying model: {model_name}...")
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": "Say 'API test successful' if you can read this."}],
                max_tokens=10
            )
            print(f"Success on {model_name}! Response from Groq:")
            print(response.choices[0].message.content)
            return
        except Exception as e:
            print(f"Failed to use model {model_name}: {e}")
            
    print("All configured Groq models failed. Check your API key and model names.")

if __name__ == "__main__":
    test_api()
