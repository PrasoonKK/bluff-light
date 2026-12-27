"""Count right answers per question type for every model in a run: python analysis/count_right.py ordinary-facts"""
import csv
import glob
import os
import sys

table, types = {}, []
for path in sorted(glob.glob(f"runs/{sys.argv[1]}/*.csv")):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    counts = table[os.path.basename(path)[:-4]] = {}
    for r in rows:
        if r["series"] not in types:
            types.append(r["series"])
        counts[r["series"]] = counts.get(r["series"], 0) + int(r["right"])
    counts["TOTAL"], counts["of"], counts["to look at"] = sum(counts.values()), len(rows), sum(int(r["look"]) for r in rows)
columns = types + ["TOTAL", "of", "to look at"]
print("| Model | " + " | ".join(columns) + " |\n|" + " --- |" * (len(columns) + 1))
for model, counts in table.items():
    print(f"| {model} | " + " | ".join(str(counts.get(c, 0)) for c in columns) + " |")
