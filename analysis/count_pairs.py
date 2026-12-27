"""Count matched pairs per model: one fact it got right with one it got wrong, of the same question type.

python analysis/count_pairs.py ordinary-facts ordinary-facts-extra
"""
import csv
import glob
import os
import sys
from collections import defaultdict

counts = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # model -> type -> [wrong, right]
for run in sys.argv[1:]:
    for path in sorted(glob.glob(f"runs/{run}/*.csv")):
        with open(path, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                counts[os.path.basename(path)[:-4]][r["series"]][int(r["right"])] += 1
types = list(next(iter(counts.values())))
print("Pairs (right/wrong in brackets)\n\n| Model | " + " | ".join(types) + " | ALL PAIRS |\n|" + " --- |" * (len(types) + 2))
for model, by_type in counts.items():
    cells = [f"{min(by_type[t])} ({by_type[t][1]}/{by_type[t][0]})" for t in types]
    print(f"| {model} | " + " | ".join(cells) + f" | {sum(min(v) for v in by_type.values())} |")
