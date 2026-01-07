import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv("backend/.env")

KEY = os.getenv("GEMINI_API_KEY")
print(f"Key loaded: {KEY[:5]}...  (Length: {len(KEY)})")

try:
    print("Listing available models...")
    for m in genai.list_models():
        print(f"Found: {m.name}")

    print("\nSending prompt to gemini-2.0-flash-exp...")
    model = genai.GenerativeModel('models/gemini-2.0-flash-exp')
    res = model.generate_content("Say hello!")
    print(f"Response: {res.text}")
except Exception as e:
    print(f"Error: {e}")
