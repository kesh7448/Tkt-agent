import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()
MODEL = os.getenv("GEMINI_MODEL")

ticket = "VPN keeps disconnecting every 10 minutes since the Windows update. I work remotely and can't access the server."

def ask(prompt, temperature=0.0, system=None):
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=500,
            system_instruction=system,
        ),
    )
    usage = response.usage_metadata
    print(f"[tokens in: {usage.prompt_token_count}, out: {usage.candidates_token_count}]")
    return response.text

# Experiment 1: plain question
print(ask(f"Classify this IT ticket: {ticket}"))
print("-" * 40)

# Experiment 2: system prompt gives the model a role and rules
system = (
    "You are an IT helpdesk triage assistant. "
    "Reply with exactly one category from: VPN, Password, Access, Hardware, Software, Other. "
    "Output only the category word."
)
print(ask(ticket, system=system))
print("-" * 40)

# Experiment 3: temperature, run the same prompt 3 times at 0 and at 1
for t in (0.0, 1.0):
    print(f"temperature = {t}")
    for _ in range(3):
        print(ask("Write a one-line greeting for an IT helpdesk bot.", temperature=t))