import os, time, csv
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
client = genai.Client()
MODEL = os.getenv("GEMINI_MODEL")

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
OUT = DATA / "tickets.csv"

CATEGORIES = ["VPN", "Password", "Access", "Hardware", "Software", "Network", "Email", "Other"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
TARGET_PER_CATEGORY = 40
TICKETS_PER_BATCH = 20

class Ticket(BaseModel):
    text: str
    category: str
    priority: str

SYSTEM = (
    "You generate realistic IT helpdesk tickets for a software company's employees. "
    "Make them messy like real tickets: some with typos, some very short, some long and angry, "
    "some missing key details, some mentioning two problems (label the main one). "
    "About 20 percent should be ambiguous or borderline between two categories. "
    "Vary tone, length, and the tools mentioned. Never include real people, real company names, "
    "or real credentials. Use priorities realistically: most Low or Medium, a few High, very few Critical."
)

def generate_once(category):
    prompt = (
        f"Generate {TICKETS_PER_BATCH} different IT support tickets whose main category is '{category}'. "
        f"Allowed priorities: {PRIORITIES}. Return only the tickets."
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            temperature=1.0,
            response_mime_type="application/json",
            response_schema=list[Ticket],
        ),
    )
    return response.parsed or []

def generate_with_retry(category, tries=6):
    for attempt in range(tries):
        try:
            return generate_once(category)
        except Exception as e:
            msg = str(e)
            if "503" in msg or "429" in msg or "UNAVAILABLE" in msg:
                wait = min(10 * 2 ** attempt, 120)
                print(f"  Busy/limit hit, waiting {wait}s (attempt {attempt + 1}/{tries})")
                time.sleep(wait)
            else:
                print(f"  Error: {msg[:200]}")
                return []
    return []

def load_existing():
    if not OUT.exists():
        return []
    with open(OUT, encoding="utf-8") as f:
        return [{"text": r["text"], "category": r["category"], "priority": r["priority"]}
                for r in csv.DictReader(f)]

def save(tickets):
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "text", "category", "priority"])
        for i, t in enumerate(tickets, 1):
            w.writerow([i, t["text"], t["category"], t["priority"]])

tickets = load_existing()
seen = {t["text"].strip().lower() for t in tickets}
print(f"Resuming with {len(tickets)} existing tickets")

for cat in CATEGORIES:
    count = sum(1 for t in tickets if t["category"] == cat)
    stalls = 0
    while count < TARGET_PER_CATEGORY and stalls < 3:
        batch = generate_with_retry(cat)
        added = 0
        for t in batch:
            key = t.text.strip().lower()
            if key in seen or t.category not in CATEGORIES or t.priority not in PRIORITIES:
                continue
            seen.add(key)
            tickets.append({"text": t.text, "category": t.category, "priority": t.priority})
            added += 1
        stalls = stalls + 1 if added == 0 else 0
        count = sum(1 for t in tickets if t["category"] == cat)
        save(tickets)
        print(f"{cat}: {count}/{TARGET_PER_CATEGORY} (total {len(tickets)})")
        time.sleep(5)

print(f"Done. {len(tickets)} tickets in {OUT}")