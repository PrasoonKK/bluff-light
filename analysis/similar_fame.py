"""Does the main finder still tell wrong from right when both things are about equally famous? Run after main_finder.py.

Rule, fixed on 29 Dec 2026 before any finder result was looked at in the session that wrote this:
- Uses the held-back light scores in runs/main-finder/ (five splits). Nothing is trained or chosen here.
- Pairs: one wrong and one right answer, same question type, same held-back group, monthly Wikipedia page views
  within 1.25 times of each other.
- Score: how often the wrong one has the higher light. Pairs where the right one is more famous and pairs where it is
  less famous count half each, so following page views alone gives exactly 50%, the same as guessing.
- 95% range: facts drawn again at random 2,000 times.
- PASS: the whole range is above 50%. FAIL: it is not, and the score is under 55%. UNCLEAR: anything else.
- Reported for all seven models, whatever comes out. The model's own confidence is shown on the same pairs for contrast.
"""
import csv
import math

import numpy as np

SETS = ("ordinary-facts", "ordinary-facts-extra")
LIMIT, SPLITS, DRAWS = math.log(1.25), 5, 2000


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


views = {r["id"]: math.log(float(r["monthly_views"])) for s in SETS for r in read(f"questions/{s}.csv")}


def score(won, side, weight):
    """Average of the two halves: right one more famous (side 1), right one less famous (side -1)."""
    return np.mean([(won * weight)[side == s].sum() / weight[side == s].sum() for s in (1, -1)])


def test(name, rng):
    rows = read(f"runs/main-finder/{name}.csv")
    sure = {r["id"]: float(r["confidence"]) for s in SETS for r in read(f"runs/{s}/{name}.csv")}
    right = np.array([r["right"] == "1" for r in rows])
    kind = np.array([r["series"] for r in rows])
    fame = np.array([views[r["id"]] for r in rows])
    doubt = -np.nan_to_num(np.array([sure[r["id"]] for r in rows]), nan=-99.0)
    near = (~right[:, None] & right[None] & (kind[:, None] == kind[None])
            & (np.abs(fame[:, None] - fame[None]) <= LIMIT) & (fame[:, None] != fame[None]))
    a, b, won = [], [], {"light": [], "confidence": [], "fame": []}
    for s in range(1, SPLITS + 1):
        light = np.array([float(r[f"light_{s}"]) for r in rows])
        group = np.array([r[f"group_{s}"] for r in rows])
        i, j = np.nonzero(near & (group[:, None] == group[None]))
        a.append(i), b.append(j)
        for key, v in (("light", light), ("confidence", doubt), ("fame", -fame)):
            won[key].append((v[i] > v[j]) + (v[i] == v[j]) / 2)
    a, b = np.concatenate(a), np.concatenate(b)
    won = {k: np.concatenate(v) for k, v in won.items()}
    side = np.sign(fame[b] - fame[a])
    one = np.ones(len(a))
    assert abs(score(won["fame"], side, one) - 0.5) < 1e-9
    again = []
    for _ in range(DRAWS):
        n = np.bincount(rng.integers(len(rows), size=len(rows)), minlength=len(rows))
        again.append([score(won[k], side, n[a] * n[b]) for k in ("light", "confidence")])
    low, high = np.percentile(again, [2.5, 97.5], axis=0)
    mid, conf = score(won["light"], side, one), score(won["confidence"], side, one)
    verdict = "PASS" if low[0] > 0.5 else "FAIL" if mid < 0.55 else "UNCLEAR"
    pairs = len(set(zip(a, b)))
    print(f"| {name} | {pairs} | {len(set(a))} wrong, {len(set(b))} right | {mid:.1%} ({low[0]:.1%} to {high[0]:.1%}) | {verdict} | "
          f"{conf:.1%} ({low[1]:.1%} to {high[1]:.1%}) |")


if __name__ == "__main__":
    print("| Model | Different pairs | Facts used | Finder score (95% range) | Verdict | Model's own confidence |\n" + "|" + " --- |" * 6)
    for name in [f"PIT-4B-{y}" for y in range(2014, 2026, 2)] + ["SmolLM2-1.7B"]:
        test(name, np.random.default_rng(0))
