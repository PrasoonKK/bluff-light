"""No-year test (Phase 3, second check): is the jump still there when no question names a year?

python analysis/no_year_test.py ask PIT-4B-2014 SmolLM2-1.7B     asks and scores (needs the graphics card)
python analysis/no_year_test.py report                           prints the result from runs/no-year/

The questions (questions/no-year.csv) and the rule (notes/no-year-test.md) were approved on 29 Dec 2026, before
any AI had seen a question. This script only carries them out. Nothing is trained or chosen here.
"""
import csv
import itertools
import json
import os
import sys
import time

import numpy as np
import torch
from safetensors import safe_open
from safetensors.torch import save_file

from knowledge_check import LAYERED, MAX_TOKENS, SHOTS, ask, load, read_answers
from marking import mark
from save_states import states_of
from staircase import PIT, above, finder, read
from year_test import MEASURES, NAMES, cut, doubt, event_jump

SMOL = "SmolLM2-1.7B"
YEARS = np.arange(2012, 2024)


def run(name, test="no-year"):  # familiar_words_test.py uses this too
    start = time.time()
    rows = [r for r in read(f"questions/{test}.csv") if name not in PIT or int(r["year"]) < 2024]
    known = [r for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"questions/{s}.csv")]
    with safe_open(f"states/{name}.safetensors", "pt") as f:
        place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
        base = f.get_tensor("states")[[place[r["id"]] for r in known]]
    tok, model, version = load(name)
    check = list(range(0, 575, 58))  # ten ordinary facts go along, to check this run against the saved states
    questions = [r["question"] for r in rows] + [known[i]["question"] for i in check]
    states = states_of(name, model, [tok(f"{SHOTS}Question: {q}\nAnswer:").input_ids for q in questions],
                       len(tok(SHOTS.rstrip("\n")).input_ids))
    assert states.isfinite().all()
    x, b, score = states.float().numpy(), base.float().numpy(), {}
    for m in MEASURES:
        if m == "doubt_first":
            new, old = doubt(name, model, states[:, -1]), doubt(name, model, base[:, -1])
        else:
            kind = {"light": "main", "familiarity": "comparison"}[m]
            new, old = finder(kind, name, x), finder(kind, name, b)
        score[m] = (new - old.mean()) / old.std()
        gap = np.abs(score[m][len(rows):] - (old[check] - old.mean()) / old.std()).max()
        assert gap < 0.15, (name, m, gap)
    asked = [r["question"] for r in rows]
    answers = (read_answers(tok, model.answer(tok, SHOTS, asked, MAX_TOKENS)) if name in LAYERED
               else [a for q in asked for a in ask(tok, model, [q])])
    with open(f"runs/{test}/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "year", "question", "accepted_answers", "answer", "right", "look", *MEASURES, "version"])
        for i, (r, a) in enumerate(zip(rows, answers)):
            ok, look = mark(a[0], r["accepted_answers"].split("|"))
            w.writerow([r["id"], r["year"], r["question"], r["accepted_answers"], a[0], int(ok), int(look),
                        *(f"{score[m][i]:.4f}" for m in MEASURES), version])
    save_file({"states": states}, f"states/{test}-{name}.safetensors")
    print(f"{name}: done in {time.time() - start:.0f}s, check questions match", flush=True)
    del model
    torch.cuda.empty_cache()


def jump(block, cutoff, skip=0):  # block: [..., year, film]
    return block[..., YEARS > cutoff + skip, :].mean((-1, -2)) - block[..., YEARS < cutoff, :].mean((-1, -2))


def report():
    data = {n: read(f"runs/no-year/{n}.csv") for n in PIT + [SMOL]}
    grid = np.array([[[[float(r[m]) for r in data[n] if r["year"] == str(y)] for y in YEARS] for m in MEASURES] for n in PIT])
    assert grid.shape == (6, 3, 12, 10)
    cutoffs = [cut(n) for n in PIT[:5]]
    true = np.array([jump(grid[i], c) for i, c in enumerate(cutoffs)])
    rng = np.random.default_rng(0)
    again = []
    for _ in range(2000):
        pick = rng.integers(10, size=(12, 10))
        g = np.take_along_axis(grid, pick[None, None], 3)
        again.append([jump(g[i], c) for i, c in enumerate(cutoffs)])
    again = np.array(again)
    lo, hi = np.percentile(again, [2.5, 97.5], axis=0)
    alo, ahi = np.percentile(again.mean(1), [2.5, 97.5], axis=0)
    swaps = np.array([np.mean([jump(grid[i], c) for i, c in enumerate(p)], 0) for p in itertools.permutations(cutoffs)])
    rank = (swaps >= swaps[0] - 1e-9).sum(0)
    print("| Model | " + " | ".join(NAMES) + " | Light's jump on events (Day 6) | Share |\n|" + " --- |" * 6)
    for i, n in enumerate(PIT[:5]):
        e = event_jump(n, "light")
        print(f"| {n} | " + " | ".join(f"{true[i, m]:+.2f} ({lo[i, m]:+.2f} to {hi[i, m]:+.2f})" for m in range(3)) + f" | {e:+.2f} | {true[i, 0] / e:.0%} |")
    print("| Average | " + " | ".join(f"{true[:, m].mean():+.2f} ({alo[m]:+.2f} to {ahi[m]:+.2f})" for m in range(3)) + " | | |")
    print("| Jump above zero | " + " | ".join(f"{(true[:, m] > 0).sum()} of 5" for m in range(3)) + " | | |")
    print("| Rank of the true order, of 120 | " + " | ".join(map(str, rank)) + " | | |")
    print("| Average jump over all 120 orders | " + " | ".join(f"{v:+.2f}" for v in swaps.mean(0)) + " | | |")
    enough = sum(r["right"] == "1" for r in data["PIT-4B-2024"])
    three = [(true[:, 0] > 0).sum() >= 4, rank[0] <= 12, alo[0] > 0]
    print(f"\n2024 AI: {enough} of 120 right (36 needed). Pass conditions: {[bool(t) for t in three]}")
    print("RESULT: " + ("CANNOT TELL" if enough < 36 else "PASS" if all(three) else "FAIL"))

    print("\nRight answers, and how often an after film scores above a before film (50% = guessing)\n\n| Model | Before, right | After, right | Light: after against before-right | after against before-wrong | "
          "before-wrong against before-right | Familiarity: after against before-right | Doubt: after against before-right | Jump without first year after |\n|" + " --- |" * 9)
    for i, n in enumerate(PIT + [SMOL]):
        c = cut(n)
        b, a = [r for r in data[n] if int(r["year"]) < c], [r for r in data[n] if int(r["year"]) > c]
        br, bw = [r for r in b if r["right"] == "1"], [r for r in b if r["right"] == "0"]
        v = lambda rs, m="light": [float(r[m]) for r in rs]
        p = lambda h, l: f"{above(h, l):.0%}" if h and l else "-"
        late = f"{jump(grid[i], c, 1)[0]:+.2f}" if n in PIT[:4] else "-"
        print(f"| {n} | {len(br)} of {len(b)} | {sum(r['right'] == '1' for r in a)} of {len(a)} | {p(v(a), v(br))} | {p(v(a), v(bw))} | {p(v(bw), v(br))} | "
              f"{p(v(a, 'familiarity'), v(br, 'familiarity'))} | {p(v(a, 'doubt_first'), v(br, 'doubt_first'))} | {late} |")
        if n == SMOL:
            print(f"\nSmolLM2 jump (2025 and 2026 films minus earlier films it got right): "
                  + "; ".join(f"{k} {np.mean(v(a, m)) - np.mean(v(br, m)):+.2f}" for k, m in zip(NAMES, MEASURES)))
    print("\nLight by release year (average of ten films)\n\n| Model | " + " | ".join(map(str, YEARS)) + " |\n|" + " --- |" * 13)
    for i, n in enumerate(PIT):
        print(f"| {n[-4:]} | " + " | ".join(f"*{v:+.2f}*" if y == cut(n) else f"{v:+.2f}" for y, v in zip(YEARS, grid[i, 0].mean(1))) + " |")


if __name__ == "__main__":
    os.makedirs("runs/no-year", exist_ok=True)
    if sys.argv[1] == "ask":
        torch.cuda.set_per_process_memory_fraction(0.92)
        for n in sys.argv[2:]:
            run(n)
    else:
        report()
