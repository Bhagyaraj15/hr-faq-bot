import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv("backend/.env")

KEY = os.getenv("GEMINI_API_KEY")
print(f"Key loaded: {KEY[:10]}...  (Length: {len(KEY)})")

genai.configure(api_key=KEY)

# First list available models
print("\nListing available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in str(m.supported_generation_methods):
            print(f"  - {m.name}")
except Exception as e:
    print(f"Error listing models: {e}")

# Test with the model we're using
MODEL_NAME = 'models/gemini-2.0-flash-exp'
print(f"\nTesting {MODEL_NAME}...")
try:
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content("Say 'Hello, I am working!' in one sentence.")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
