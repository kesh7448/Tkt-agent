import csv
from pathlib import Path

path = Path(__file__).resolve().parent / "data" / "eval_set.csv"
rows = list(csv.DictReader(open(path, encoding="utf-8")))
done = [r for r in rows if r["true_category"].strip()]

cat_match = sum(r["true_category"].strip() == r["generated_category"] for r in done)
pri_match = sum(r["true_priority"].strip() == r["generated_priority"]
                for r in done if r["true_priority"].strip())

print(f"Labeled: {len(done)}/{len(rows)}")
if done:
    print(f"Category agreement with generator: {cat_match}/{len(done)} ({cat_match / len(done):.0%})")
    print(f"Priority agreement with generator: {pri_match}/{len(done)} ({pri_match / len(done):.0%})")