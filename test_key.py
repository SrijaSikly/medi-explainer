import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
key = os.getenv("GEMINI_API_KEY")

if not key:
    print("No key found. Check your .env file.")
else:
    client = genai.Client(api_key=key)
    for m in client.models.list():
        if "flash" in m.name:
            print(m.name)
    print("Key works!")