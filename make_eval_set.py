import csv, random
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "data" / "tickets.csv"
OUT = ROOT / "data" / "eval_set.csv"
EVAL_SIZE = 50

random.seed(42)
rows = list(csv.DictReader(open(SRC, encoding="utf-8")))

# Group by category, then pick in rotation so every category is represented
by_cat = defaultdict(list)
for r in rows:
    by_cat[r["category"]].append(r)
for cat_rows in by_cat.values():
    random.shuffle(cat_rows)

sample = []
while len(sample) < EVAL_SIZE and any(by_cat.values()):
    for cat in sorted(by_cat):
        if by_cat[cat] and len(sample) < EVAL_SIZE:
            sample.append(by_cat[cat].pop())

random.shuffle(sample)  # so the labeling order doesn't reveal the category

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "text", "generated_category", "generated_priority",
                "true_category", "true_priority", "notes"])
    for r in sample:
        w.writerow([r["id"], r["text"], r["category"], r["priority"], "", "", ""])

print(f"Created {OUT} with {len(sample)} tickets")