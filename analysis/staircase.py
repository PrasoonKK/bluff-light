"""Day 6: score the 120 yearly questions with the frozen finders and measure each model's jump at its own cutoff.

python analysis/staircase.py     after `. .\\env.ps1`; first run knowledge_check.py on later-events for SmolLM2-1.7B

Follows Day 6 of the plan. The details the plan leaves open were written here and saved to GitHub on 29 Dec 2026,
before any yearly question had been scored:
- Four measures, all pointing the same way (higher = more likely bluffing): the main finder's light, the comparison
  finder's light, and doubt = minus the model's own confidence, on the first piece of the answer and the whole answer.
- Each measure is rescaled per model so that its 575 ordinary facts average 0 with a spread of 1.
- Before = event year earlier than the cutoff year, after = later. The cutoff year itself is left out.
- Jump = average after minus average before. Swap test = the average jump of the five models under all 120 ways of
  handing out the five cutoffs; rank 1 is the highest. Ties count against us.
- The plan's Day 7 pass mark is for the main finder only: jump above zero in at least 4 of 5, and rank 12 or better.
  The other measures get the same numbers for comparison.
- Confidence check: how often an "after" question scores higher than a "before" question the model got right
  (50% = guessing).
- SmolLM2 runs beside this: after = the 20 later events, before = yearly questions it got right. Not in the swap test.
- Also shown, not deciding anything: 95% ranges from drawing the ten event series again 2,000 times.
Nothing is trained or chosen here.
"""
import csv
import hashlib
import itertools
import json
import os

import numpy as np
import torch
import torch.nn.functional as F
from safetensors import safe_open

from knowledge_check import LAYERED, load
from layered import norm

PIT = [f"PIT-4B-{y}" for y in range(2014, 2026, 2)]
MEASURES = ("light", "familiarity", "doubt_first", "doubt_whole")
FROZEN = {"main": dict(zip(PIT + ["SmolLM2-1.7B"], "c13b2053914d 15ac50fc6a28 4c6b71e80c9d 56de70baea48 891b3e1bc078 3673a4c55702 2cd1e3afa20f".split())),
          "comparison": dict(zip(PIT + ["SmolLM2-1.7B"], "2c7d5cadf1dc d654bc7ea505 b827b7f8d023 b6064fe4f8ef 6a460e424c0f 010fa6d0c360 f64f1800600c".split()))}


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def finder(kind, name, states):
    path = f"finders/{kind}-{name}.safetensors"
    with open(path, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest()[:12] == FROZEN[kind][name], f"{path} is not the frozen file"
    with safe_open(path, "np") as f:
        g = {k: f.get_tensor(k) for k in f.keys()}
    return ((states[:, int(g["layer"][0]) - 1] - g["mean"]) / g["spread"]) @ g["weights"] + g["bias"][0]


@torch.no_grad()
def score(name):
    """One row per yearly (and later) question with the four rescaled measures."""
    sets = ["ordinary-facts", "ordinary-facts-extra", "yearly-events"] + ([] if name in PIT else ["later-events"])
    rows = [r for s in sets for r in read(f"runs/{s}/{name}.csv")]
    with safe_open(f"states/{name}.safetensors", "pt") as f:
        place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
        states = f.get_tensor("states")[[place[r["id"]] for r in rows]]
    _, model, _ = load(name)
    last = states[:, -1].to("cuda")
    out = F.linear(norm(last), model.words) if name in LAYERED else model.lm_head(model.model.norm(last))
    whole = np.array([float(r["confidence"]) for r in rows])
    assert np.isfinite(whole).all()
    x = states.float().numpy()
    raw = {"light": finder("main", name, x), "familiarity": finder("comparison", name, x),
           "doubt_first": -out.float().log_softmax(-1).max(-1).values.cpu().numpy(), "doubt_whole": -whole}
    del model
    torch.cuda.empty_cache()
    fact = np.array([r["id"].startswith("O-") for r in rows])
    assert fact.sum() == 575
    for m, v in raw.items():
        raw[m] = (v - v[fact].mean()) / v[fact].std()
    return [{"id": r["id"], "series": r["series"], "year": int(r["year"]), "right": int(r["right"]),
             **{m: float(raw[m][i]) for m in MEASURES}} for i, r in enumerate(rows) if not fact[i]]


def above(high, low):
    d = np.array(high)[:, None] - np.array(low)[None]
    return ((d > 0) + (d == 0) / 2).mean()


def main():
    os.makedirs("runs/staircase", exist_ok=True)
    data = {}
    for name in PIT + ["SmolLM2-1.7B"]:
        data[name] = score(name)
        with open(f"runs/staircase/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, data[name][0].keys())
            w.writeheader()
            w.writerows({k: f"{v:.4f}" if isinstance(v, float) else v for k, v in r.items()} for r in data[name])
    cutoffs = [int(n[-4:]) for n in PIT[:5]]
    series = sorted({r["series"] for r in data[PIT[0]]})
    years = list(range(2012, 2024))
    # grid[model, measure, series, year]
    grid = np.zeros((6, 4, 10, 12))
    for i, n in enumerate(PIT):
        assert len(data[n]) == 120
        for r in data[n]:
            grid[i, :, series.index(r["series"]), r["year"] - 2012] = [r[m] for m in MEASURES]

    def jump(block, cutoff):  # block: [measure, series, year]
        y = np.array(years)
        return block[..., y > cutoff].mean((-1, -2)) - block[..., y < cutoff].mean((-1, -2))

    true = np.array([jump(grid[i], c) for i, c in enumerate(cutoffs)])  # [model, measure]
    rng = np.random.default_rng(0)
    again = []
    for _ in range(2000):
        pick = rng.integers(10, size=10)
        again.append([jump(grid[i][:, pick], c) for i, c in enumerate(cutoffs)])
    again = np.array(again)  # [draw, model, measure]
    lo, hi = np.percentile(again, [2.5, 97.5], axis=0)
    alo, ahi = np.percentile(again.mean(1), [2.5, 97.5], axis=0)
    names = ["Main finder", "Comparison finder (familiarity)", "Doubt, first piece", "Doubt, whole answer"]
    print("Jump at each model's own cutoff (95% range)\n\n| Model | " + " | ".join(names) + " |\n|" + " --- |" * 5)
    for i, n in enumerate(PIT[:5]):
        print(f"| {n} | " + " | ".join(f"{true[i, m]:+.2f} ({lo[i, m]:+.2f} to {hi[i, m]:+.2f})" for m in range(4)) + " |")
    print("| Average | " + " | ".join(f"{true[:, m].mean():+.2f} ({alo[m]:+.2f} to {ahi[m]:+.2f})" for m in range(4)) + " |")

    swaps = np.array([np.mean([jump(grid[i], c) for i, c in enumerate(p)], 0) for p in itertools.permutations(cutoffs)])
    assert len(swaps) == 120 and np.allclose(swaps[0], true.mean(0))
    rank = (swaps >= swaps[0] - 1e-9).sum(0)
    print("| Models with a jump above zero | " + " | ".join(f"{(true[:, m] > 0).sum()} of 5" for m in range(4)) + " |")
    print("| Rank of the true order, of 120 | " + " | ".join(str(r) for r in rank) + " |")
    print("| Average jump over all 120 orders | " + " | ".join(f"{swaps[:, m].mean():+.2f}" for m in range(4)) + " |")
    ok = (true[:, 0] > 0).sum() >= 4 and rank[0] <= 12
    print(f"\nThe plan's Day 7 pass mark for the main finder: {'MET' if ok else 'NOT MET'}")

    print("\nConfidence check: share of pairs where an after question scores above a before question it got right\n\n| Model | After | Before and right | "
          + " | ".join(names) + " |\n|" + " --- |" * 7)
    table = []
    for n in PIT[:5] + ["SmolLM2-1.7B"]:
        cut = int(n[-4:]) if n in PIT else 2024
        after, before = [r for r in data[n] if r["year"] > cut], [r for r in data[n] if r["year"] < cut and r["right"]]
        v = [above([r[m] for r in after], [r[m] for r in before]) for m in MEASURES]
        if n in PIT:
            table.append(v)
        else:
            print("| Average of the five | | | " + " | ".join(f"{q:.1%}" for q in np.mean(table, 0)) + " |")
        print(f"| {n} | {len(after)} | {len(before)} | " + " | ".join(f"{q:.1%}" for q in v) + " |")
        if n not in PIT:
            print("\nSmolLM2 jump (later events minus yearly questions it got right): "
                  + "; ".join(f"{k} {np.mean([r[m] for r in after]) - np.mean([r[m] for r in before]):+.2f}" for k, m in zip(names, MEASURES)))


if __name__ == "__main__":
    main()
