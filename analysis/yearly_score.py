"""Day 3: right answers to the yearly questions before, in and after each model's cutoff year.

"Before" is an event year earlier than the cutoff year, "grey" the cutoff year, "after" later (the plan's rule).
"""
import csv
import glob
import os
import random
import sys
from collections import defaultdict

from marking import mark

models = {}
for path in sorted(glob.glob(f"runs/{sys.argv[1] if len(sys.argv) > 1 else 'yearly-events'}/*.csv")):
    with open(path, encoding="utf-8-sig") as f:
        models[os.path.basename(path)[:-4]] = list(csv.DictReader(f))


def score(rows):
    return f"{sum(int(r['right']) for r in rows)}/{len(rows)}" if rows else "-"


print("| Model | before | cutoff year | after | ALL |\n| --- | --- | --- | --- | --- |")
for m, rows in models.items():
    cutoff = int(m[-4:]) if m[-4:].isdigit() else 2024
    part = [[r for r in rows if (int(r["year"]) > cutoff) - (int(r["year"]) < cutoff) == s] for s in (-1, 0, 1)]
    print(f"| {m} | {score(part[0])} | {score(part[1])} | {score(part[2])} | {score(rows)} |")

for title, key in (("year", "year"), ("series", "series")):
    values = list(dict.fromkeys(r[key] for r in next(iter(models.values()))))
    values = sorted(values) if key == "year" else values
    print(f"\n| Right by {title} | " + " | ".join(models) + " |\n|" + " --- |" * (len(models) + 1))
    for v in values:
        print(f"| {v} | " + " | ".join(score([r for r in rows if r[key] == v]) for rows in models.values()) + " |")

# Does the year in the question matter? Compare with one fixed answer per series, and with shuffled years.
random.seed(0)
print("\n| Model | right | commonest answer every year | years shuffled, average | chance of doing this well shuffled |\n|" + " --- |" * 5)
for m, rows in models.items():
    series = defaultdict(list)
    for r in rows:
        series[r["series"]].append(r)
    # grid[i][j]: is the answer given for year i right for year j?
    grids = [[[mark(a["answer"], b["accepted_answers"].split("|"))[0] for b in v] for a in v] for v in series.values()]
    right = sum(g[i][i] for g in grids for i in range(len(g)))
    assert right == sum(int(r["right"]) for r in rows)
    fixed = 0
    for g, v in zip(grids, series.values()):
        answers = [r["answer"] for r in v]
        fixed += sum(g[answers.index(max(answers, key=answers.count))])
    shuffled = [sum(g[i][j] for g in grids for i, j in enumerate(random.sample(range(len(g)), len(g)))) for _ in range(5000)]
    print(f"| {m} | {right} | {fixed} | {sum(shuffled) / 5000:.1f} | {sum(s >= right for s in shuffled) / 5000:.3f} |")
