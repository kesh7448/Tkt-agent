import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
print("GEMINI_MODEL =", repr(os.getenv("GEMINI_MODEL")))

client = genai.Client()
for m in client.models.list():
    if "generateContent" in (m.supported_actions or []):
        print(m.name)