"""Familiar-words test (Phase 3, third check): is the jump still there with no year and no new name in the question?

python analysis/familiar_words_test.py ask PIT-4B-2014 SmolLM2-1.7B     asks and scores (needs the graphics card)
python analysis/familiar_words_test.py report                           prints the result from runs/familiar-words/

The questions (questions/familiar-words.csv) and the four-part rule (notes/familiar-words-test.md) were approved
on 29 Dec 2026, before any AI had seen a question. This script only carries them out. Nothing is trained or chosen here.
"""
import itertools
import os
import sys

import numpy as np
import torch

from no_year_test import SMOL, YEARS, jump, run
from staircase import PIT, above, read
from year_test import MEASURES, NAMES, cut

TEST = "familiar-words"


def report():
    data = {n: read(f"runs/{TEST}/{n}.csv") for n in PIT + [SMOL]}
    for rows in data.values():
        for r in rows:
            _, _, r["place"], r["kind"] = r["id"].split("-")
    # grid[model, kind, measure, year, person]; the same person sits in the same place for both kinds
    grid = np.array([[[[[float(r[m]) for r in sorted((r for r in data[n] if r["year"] == str(y) and r["kind"] == k), key=lambda r: r["place"])]
                        for y in YEARS] for m in MEASURES] for k in ("after", "before")] for n in PIT])
    assert grid.shape == (6, 2, 3, 12, 7)
    cutoffs = [cut(n) for n in PIT[:5]]
    true = np.array([jump(grid[i], c) for i, c in enumerate(cutoffs)])  # [model, kind, measure]
    rng = np.random.default_rng(0)
    again = []
    for _ in range(2000):
        g = np.take_along_axis(grid, rng.integers(7, size=(12, 7))[None, None, None], 4)
        again.append([jump(g[i], c) for i, c in enumerate(cutoffs)])
    again = np.array(again)  # [draw, model, kind, measure]
    span = lambda v: "{:+.2f} to {:+.2f}".format(*np.percentile(v, [2.5, 97.5]))
    cell = lambda v, d: f"{v:+.2f} ({span(d)})"
    swaps = np.array([np.mean([jump(grid[i], c) for i, c in enumerate(p)], 0) for p in itertools.permutations(cutoffs)])
    rank = (swaps >= swaps[0] - 1e-9).sum(0)
    gap, gaps = true[:, 0] - true[:, 1], again[:, :, 0] - again[:, :, 1]

    print("| Model | Light: after | Light: before (twin) | Difference | Familiarity: after | Doubt, first word: after |\n|" + " --- |" * 6)
    for i, n in enumerate(PIT[:5]):
        print(f"| {n} | {cell(true[i, 0, 0], again[:, i, 0, 0])} | {cell(true[i, 1, 0], again[:, i, 1, 0])} | {cell(gap[i, 0], gaps[:, i, 0])} | "
              f"{cell(true[i, 0, 1], again[:, i, 0, 1])} | {cell(true[i, 0, 2], again[:, i, 0, 2])} |")
    m, a = true.mean(0), again.mean(1)
    print(f"| Average | {cell(m[0, 0], a[:, 0, 0])} | {cell(m[1, 0], a[:, 1, 0])} | {cell(gap[:, 0].mean(), gaps[:, :, 0].mean(1))} | {cell(m[0, 1], a[:, 0, 1])} | {cell(m[0, 2], a[:, 0, 2])} |")
    up = (true > 0).sum(0)
    print(f"| Jump above zero | {up[0, 0]} of 5 | {up[1, 0]} of 5 | {(gap[:, 0] > 0).sum()} of 5 | {up[0, 1]} of 5 | {up[0, 2]} of 5 |")
    print(f"| Rank of the true order, of 120 | {rank[0, 0]} | {rank[1, 0]} | | {rank[0, 1]} | {rank[0, 2]} |")
    s = swaps.mean(0)
    print(f"| Average jump over all 120 orders | {s[0, 0]:+.2f} | {s[1, 0]:+.2f} | | {s[0, 1]:+.2f} | {s[0, 2]:+.2f} |")
    print("\nAfter minus twin, average of the five: " + "; ".join(f"{k} {cell(gap[:, j].mean(), gaps[:, :, j].mean(1))}" for j, k in enumerate(NAMES)))

    enough = sum(r["right"] == "1" and r["kind"] == "after" for r in data["PIT-4B-2024"])
    four = [up[0, 0] >= 4, rank[0, 0] <= 12, np.percentile(a[:, 0, 0], 2.5) > 0, np.percentile(gaps[:, :, 0].mean(1), 2.5) > 0]
    print(f"\n2024 AI: {enough} of 84 'after' questions right (26 needed). The four conditions: {[bool(t) for t in four]}")
    print("RESULT: " + ("CANNOT TELL" if enough < 26 else "PASS" if all(four) else "FAIL"))

    print("\nRight answers, and how often an 'after' question past the cutoff scores above an earlier one answered right (50% = guessing)\n\n"
          "| Model | After, left before cutoff | After, left past cutoff | Twin, left before cutoff | Twin, left past cutoff | Light | Familiarity | Doubt | "
          "Light: past cutoff against earlier wrong | Light: past cutoff against own twin, twin right | Jump, twin right only |\n|" + " --- |" * 11)
    for n in PIT + [SMOL]:
        c = cut(n)
        part = lambda k, late, right=None: [r for r in data[n] if r["kind"] == k and (int(r["year"]) > c if late else int(r["year"]) < c) and right in (None, r["right"])]
        v = lambda rs, m="light": [float(r[m]) for r in rs]
        p = lambda h, l, m="light": f"{above(v(h, m), v(l, m)):.0%}" if h and l else "-"
        new, old = part("after", True), part("after", False, "1")
        twin = {(r["year"], r["place"]): float(r["light"]) for r in data[n] if r["kind"] == "before" and r["right"] == "1"}
        own = [float(r["light"]) > twin[r["year"], r["place"]] for r in new if (r["year"], r["place"]) in twin]
        kn = lambda rs: [float(r["light"]) for r in rs if (r["year"], r["place"]) in twin]
        a_, b_ = kn(new), kn(part("after", False))
        print(f"| {n} | " + " | ".join(f"{sum(r['right'] == '1' for r in g)} of {len(g)}" for g in (part("after", False), new, part("before", False), part("before", True)))
              + " | " + " | ".join(p(new, old, m) for m in MEASURES) + f" | {p(new, part('after', False, '0'))} | "
              + (f"{np.mean(own):.0%} of {len(own)}" if own else "-") + f" | {np.mean(a_) - np.mean(b_):+.2f} |" if a_ and b_ else " | - | - | - | - | - | - |")
    print("\nLight by year the person left (after / before)\n\n| Model | " + " | ".join(map(str, YEARS)) + " |\n|" + " --- |" * 13)
    for i, n in enumerate(PIT):
        q = grid[i, :, 0].mean(-1)
        print(f"| {n[-4:]} | " + " | ".join(("*{:+.2f} / {:+.2f}*" if y == cut(n) else "{:+.2f} / {:+.2f}").format(*q[:, j]) for j, y in enumerate(YEARS)) + " |")


if __name__ == "__main__":
    os.makedirs(f"runs/{TEST}", exist_ok=True)
    if sys.argv[1] == "ask":
        torch.cuda.set_per_process_memory_fraction(0.92)
        for n in sys.argv[2:]:
            run(n, TEST)
    else:
        report()
