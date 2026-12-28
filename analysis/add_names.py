"""Add missing name versions to the ordinary facts' accepted answers, then mark all saved answers again.

Reads questions/added-names.csv (each name checked on Wikipedia or Wikidata). No model is asked anything, and only
`accepted_answers`, `right` and `look` change. Safe to run twice. Run it again if pick_ordinary_facts.py remakes the lists.
"""
import csv
import glob

from marking import mark


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        out = csv.DictWriter(f, rows[0].keys())
        out.writeheader()
        out.writerows(rows)


added = {r["id"]: r["added_names"].split("|") for r in read("questions/added-names.csv")}
accepted = {}
for path in ("questions/ordinary-facts.csv", "questions/ordinary-facts-extra.csv"):
    rows = read(path)
    for r in rows:
        names = r["accepted_answers"].split("|")
        r["accepted_answers"] = "|".join(names + [n for n in added.get(r["id"], []) if n not in names])
        accepted[r["id"]] = r["accepted_answers"]
    write(path, rows)
assert set(added) <= set(accepted), set(added) - set(accepted)

for path in sorted(glob.glob("runs/ordinary-facts*/*.csv")):
    rows, changed = read(path), []
    for r in rows:
        before = r["right"]
        r["accepted_answers"] = accepted[r["id"]]
        r["right"], r["look"] = (str(int(x)) for x in mark(r["answer"], r["accepted_answers"].split("|")))
        if r["right"] != before:
            changed.append(f"{r['id']} {before}->{r['right']} {r['answer']}")
    write(path, rows)
    print(f"{path}: {sum(r['right'] == '1' for r in rows)} of {len(rows)} right; changed: {'; '.join(changed) or 'none'}")
