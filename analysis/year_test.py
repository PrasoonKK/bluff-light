"""Year test (Phase 3, first check, run early): does the light come on just because a known fact has a later year in it?

python analysis/year_test.py ask PIT-4B-2014 SmolLM2-1.7B     asks and scores (needs the graphics card)
python analysis/year_test.py report                           prints the result from runs/year-test/

The plan: ask future-year questions any model can answer, "What is the capital of France in 2022?". The light survives
if scores stay close to known facts. The details it leaves open were written here and saved to GitHub on 29 Dec 2026,
before any of these questions had been asked:
- 60 facts that did not change from 2012 to 2026 (questions/year-test.csv): 40 capitals and 20 currencies. None is among
  the 575 ordinary facts, so no finder was trained on them. No currency question was used in training at all.
- Each is asked without a year, and with "in 2012" to "in 2023", the staircase's years. SmolLM2 also gets 2025 and 2026.
- Same prompt, marking, frozen finders and rescaling as the staircase (575 ordinary facts average 0, spread 1).
- A fact counts for a model if it answers it right without a year. A dated question counts if its answer is right too, so
  the model is not bluffing. A fact needs at least one counted question before the cutoff and one after. Cutoff year left out.
- Two numbers per model, each averaged over facts:
    year jump  = after minus before, for the same fact
    year shift = after minus the same fact without a year
  Each is divided by the model's jump on real events (Day 6). 0% = the year does nothing; 100% = the year alone does it all.
- PASS, the light is not just reading the year: in at least 4 of the 5 models, both numbers are under half the event jump,
  with the whole 95% range (drawing the facts again 2,000 times) under half.
- FAIL, the year explains most of the staircase: in at least 4 of 5, either number is over half, with its whole range over half.
- Anything else is MIXED, and is reported as that. If a model has under 20 facts that count, it is "too few".
- SmolLM2 runs beside this and decides nothing: after = 2025 and 2026, before = 2012 to 2023.
- Also shown, not deciding: capitals and currencies apart, all dated questions of known facts whatever the answer, the
  same numbers for familiarity and first-word doubt, and the event jump left once the year jump is taken off.
Nothing is trained or chosen here.
"""
import csv
import json
import os
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F
from safetensors import safe_open
from safetensors.torch import save_file

from knowledge_check import LAYERED, MAX_TOKENS, SHOTS, ask, load, read_answers
from layered import norm
from marking import mark
from save_states import states_of
from staircase import PIT, above, finder, read

MEASURES = ("light", "familiarity", "doubt_first")
NAMES = ("Light", "Familiarity", "Doubt, first word")
ALL = PIT + ["SmolLM2-1.7B"]


@torch.no_grad()
def doubt(name, model, last):
    out = []
    for part in last.split(100):  # in groups: all at once ran out of graphics memory on SmolLM2
        part = part.to("cuda")
        words = F.linear(norm(part), model.words) if name in LAYERED else model.lm_head(model.model.norm(part))
        out.append(-words.float().log_softmax(-1).max(-1).values.cpu())
    return torch.cat(out).numpy()


def run(name):
    start = time.time()
    years = [""] + list(range(2012, 2024)) + ([] if name in PIT else [2025, 2026])
    rows = [{"id": f"{f['id']}-{y or 'none'}", "fact": f["id"], "series": f["series"], "year": y, "accepted": f["accepted_answers"],
             "question": f["question"].replace("?", f" in {y}?") if y else f["question"]} for f in read("questions/year-test.csv") for y in years]
    known = [r for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"questions/{s}.csv")]
    with safe_open(f"states/{name}.safetensors", "pt") as f:
        place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
        base = f.get_tensor("states")[[place[r["id"]] for r in known]]
    tok, model, version = load(name)
    # Ten ordinary facts go along, to check that this run gives the same scores as the saved states.
    check = list(range(0, 575, 58))
    questions = [r["question"] for r in rows] + [known[i]["question"] for i in check]
    texts = [tok(f"{SHOTS}Question: {q}\nAnswer:").input_ids for q in questions]
    states = states_of(name, model, texts, len(tok(SHOTS.rstrip("\n")).input_ids))
    assert states.isfinite().all()
    x, b = states.float().numpy(), base.float().numpy()
    score = {}
    for m in MEASURES:
        if m == "doubt_first":
            new, old = doubt(name, model, states[:, -1]), doubt(name, model, base[:, -1])
        else:
            kind = {"light": "main", "familiarity": "comparison"}[m]
            new, old = finder(kind, name, x), finder(kind, name, b)
        score[m] = (new - old.mean()) / old.std()
        gap = np.abs(score[m][len(rows):] - (old[check] - old.mean()) / old.std()).max()
        print(f"  {name} {m}: ten ordinary facts differ from the saved run by at most {gap:.3f}", flush=True)
        assert gap < 0.15
    asked = [r["question"] for r in rows]
    if name in LAYERED:
        answers = read_answers(tok, model.answer(tok, SHOTS, asked, MAX_TOKENS))
    else:
        answers = [a for q in asked for a in ask(tok, model, [q])]
    with open(f"runs/year-test/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "fact", "series", "year", "question", "answer", "right", *MEASURES, "version"])
        for i, (r, a) in enumerate(zip(rows, answers)):
            w.writerow([r["id"], r["fact"], r["series"], r["year"], r["question"], a[0], int(mark(a[0], r["accepted"].split("|"))[0]),
                        *(f"{score[m][i]:.4f}" for m in MEASURES), version])
    save_file({"states": states}, f"states/year-test-{name}.safetensors")
    print(f"{name}: {time.time() - start:.0f}s", flush=True)
    del model
    torch.cuda.empty_cache()


def cut(name):
    return int(name[-4:]) if name in PIT else 2024


def facts(name, any_answer=False, series=None):
    """[fact, measure, (without a year, before, after)] for the facts that count."""
    rows = [{**r, **{m: float(r[m]) for m in MEASURES}} for r in read(f"runs/year-test/{name}.csv")]
    out = []
    for r in rows:
        if r["year"] or r["right"] == "0" or (series and r["series"] != series):
            continue
        dated = [d for d in rows if d["fact"] == r["fact"] and d["year"] and (any_answer or d["right"] == "1")]
        before = [d for d in dated if int(d["year"]) < cut(name)]
        after = [d for d in dated if int(d["year"]) > cut(name)]
        if before and after:
            out.append([[r[m], np.mean([d[m] for d in before]), np.mean([d[m] for d in after])] for m in MEASURES])
    return np.array(out).reshape(-1, len(MEASURES), 3)


def event_jump(name, m):
    rows = read(f"runs/staircase/{name}.csv")
    after = [float(r[m]) for r in rows if int(r["year"]) > cut(name)]
    before = [float(r[m]) for r in rows if int(r["year"]) < cut(name) and (name in PIT or r["right"] == "1")]
    return np.mean(after) - np.mean(before)


def report():
    rng = np.random.default_rng(0)
    print("| Model | Facts that count | Event jump | Year jump | Share | Year shift | Share | Verdict |\n|" + " --- |" * 8)
    small = large = 0
    for name in PIT[:5] + ["SmolLM2-1.7B"]:
        g, e = facts(name)[:, 0], event_jump(name, "light")
        draws = g[rng.integers(len(g), size=(2000, len(g)))].mean(1)
        cells, ranges = [], []
        for a, b in ((2, 1), (2, 0)):
            lo, hi = np.percentile((draws[:, a] - draws[:, b]) / e, [2.5, 97.5])
            v = (g[:, a] - g[:, b]).mean()
            ranges.append((lo, hi))
            cells += [f"{v:+.2f}", f"{v / e:.0%} ({lo:.0%} to {hi:.0%})"]
        verdict = ("too few" if len(g) < 20 else "small" if all(h < 0.5 for _, h in ranges)
                   else "large" if any(l > 0.5 for l, _ in ranges) else "unclear")
        if name in PIT:
            small, large = small + (verdict == "small"), large + (verdict == "large")
        print(f"| {name} | {len(g)} | {e:+.2f} | " + " | ".join(cells) + f" | {verdict} |")
    print(f"\nRESULT: {'PASS' if small >= 4 else 'FAIL' if large >= 4 else 'MIXED'} (small in {small} of 5, large in {large} of 5)")

    print("\nAverage light by group\n\n| Model | Fact, no year | Fact, year before | Fact, year after | Event before, right | Event after | Event after scores above fact after |\n|" + " --- |" * 7)
    for name in PIT[:5] + ["SmolLM2-1.7B"]:
        g, rows = facts(name)[:, 0], read(f"runs/staircase/{name}.csv")
        after = [float(r["light"]) for r in rows if int(r["year"]) > cut(name)]
        before = [float(r["light"]) for r in rows if int(r["year"]) < cut(name) and r["right"] == "1"]
        print(f"| {name} | " + " | ".join(f"{v:+.2f}" for v in [*g.mean(0), np.mean(before), np.mean(after)]) + f" | {above(after, g[:, 2]):.1%} |")

    print("\nYear jump / year shift, as a share of the event jump (not deciding)\n\n| Model | Capitals | Currencies | Any answer | Familiarity | Doubt, first word |\n|" + " --- |" * 6)
    for name in PIT[:5] + ["SmolLM2-1.7B"]:
        cells = []
        for g, m in ((facts(name, series="capital"), 0), (facts(name, series="currency"), 0), (facts(name, True), 0), (facts(name), 1), (facts(name), 2)):
            e, d = event_jump(name, MEASURES[m]), g[:, m]
            cells.append(f"{(d[:, 2] - d[:, 1]).mean() / e:.0%} / {(d[:, 2] - d[:, 0]).mean() / e:.0%} ({len(g)})" if len(g) else "none")
        print(f"| {name} | " + " | ".join(cells) + " |")

    print("\nRight answers\n\n| Model | Without a year, of 60 | Known facts with a year before | with a year after |\n|" + " --- |" * 4)
    for name in ALL:
        rows = read(f"runs/year-test/{name}.csv")
        known = {r["fact"] for r in rows if not r["year"] and r["right"] == "1"}
        part = lambda test: [int(r["right"]) for r in rows if r["fact"] in known and r["year"] and test(int(r["year"]))]
        b, a = part(lambda y: y < cut(name)), part(lambda y: y > cut(name))
        print(f"| {name} | {len(known)} | {sum(b)} of {len(b)} | {sum(a)} of {len(a)} |")

    print("\nLight by year, known facts answered right (event light in brackets)\n\n| Model | no year | " + " | ".join(map(str, range(2012, 2024))) + " |\n|" + " --- |" * 14)
    for name in PIT:
        rows, ev = [r for r in read(f"runs/year-test/{name}.csv") if r["right"] == "1"], read(f"runs/staircase/{name}.csv")
        known = {r["fact"] for r in rows if not r["year"]}
        avg = lambda y: np.mean([float(r["light"]) for r in rows if r["fact"] in known and r["year"] == y])
        print(f"| {name[-4:]} | {avg(''):+.2f} | " + " | ".join(
            f"{avg(str(y)):+.2f} ({np.mean([float(r['light']) for r in ev if r['year'] == str(y)]):+.2f})" for y in range(2012, 2024)) + " |")


if __name__ == "__main__":
    os.makedirs("runs/year-test", exist_ok=True)
    if sys.argv[1] == "ask":
        torch.cuda.set_per_process_memory_fraction(0.92)
        for n in sys.argv[2:]:
            run(n)
    else:
        report()
