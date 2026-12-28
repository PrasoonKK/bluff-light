"""Does the main finder tell us anything the model's own confidence does not? Run after main_finder.py.

python analysis/fair_confidence.py             the real test
python analysis/fair_confidence.py --shuffled  the same with the light shuffled, which should add nothing

Rule, written and saved to GitHub on 29 Dec 2026 before any result was seen:
- First-word confidence: the probability of the first piece of the answer, read from the saved states. Notes the
  model adds later, such as "Dhaka (capital)", cannot blur it.
- "Knows the confidence" = logistic regression on question type, first-word confidence and whole-answer confidence.
  "Plus the light" = the same with the main finder's held-back score added. Both learn on four groups of facts and
  are scored on the fifth, for each of the five splits.
- Score: same as main_finder.py. How often the wrong answer ranks above a right one of the same type, 50% = guessing.
- Gain = score plus the light, minus score without it. 95% range: facts drawn again at random 2,000 times, using the
  same draws for both scores.
- ADDS: the whole range is above zero. TAKES AWAY: the whole range is below zero. NOT SHOWN: anything else.
- Overall answer: "the light adds something" only if at least 4 of the 6 PIT-4B models say ADDS. SmolLM2 is reported
  beside it. This is not a new pass mark for the plan.
- Also shown, not deciding anything: the light alone against first-word confidence alone, and the gain when page views
  are known as well.
Nothing is retrained in the finder. No yearly, later or invented question is used.
"""
import csv
import json
import math
import os
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression

MODELS = [f"PIT-4B-{y}" for y in range(2014, 2026, 2)] + ["SmolLM2-1.7B"]
SETS, SPLITS, DRAWS = ("ordinary-facts", "ordinary-facts-extra"), 5, 2000


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def first_word(name):
    """Log-probability of the first piece of each ordinary fact's answer, worked out once from the saved states."""
    path = f"runs/first-word/{name}.csv"
    if not os.path.exists(path):
        import torch
        import torch.nn.functional as F
        from safetensors import safe_open
        from knowledge_check import LAYERED, load
        from layered import norm
        ids = [r["id"] for s in SETS for r in read(f"runs/{s}/{name}.csv")]
        with safe_open(f"states/{name}.safetensors", "pt") as f:
            place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
            last = f.get_tensor("states")[[place[q] for q in ids], -1].to("cuda")
        tok, model, _ = load(name)
        with torch.no_grad():
            out = F.linear(norm(last), model.words) if name in LAYERED else model.lm_head(model.model.norm(last))
            best = out.float().log_softmax(-1).max(-1)
        os.makedirs("runs/first-word", exist_ok=True)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "first_piece", "confidence"])
            w.writerows([q, tok.decode([t]), f"{v:.4f}"] for q, t, v in zip(ids, best.indices.tolist(), best.values.tolist()))
        del model
        torch.cuda.empty_cache()
    return {r["id"]: float(r["confidence"]) for r in read(path)}


def z(v):
    return (v - v.mean()) / (v.std() + 1e-9)


def test(name, shuffled):
    rows, first = read(f"runs/main-finder/{name}.csv"), first_word(name)
    runs = {r["id"]: r for s in SETS for r in read(f"runs/{s}/{name}.csv")}
    views = {r["id"]: math.log(float(r["monthly_views"])) for s in SETS for r in read(f"questions/{s}.csv")}
    wrong = np.array([r["right"] == "0" for r in rows])
    kind = np.unique([r["series"] for r in rows], return_inverse=True)[1]
    whole = np.array([float(runs[r["id"]]["confidence"]) for r in rows])
    whole = np.where(np.isnan(whole), np.nanmin(whole), whole)  # empty answers: least sure
    word, fame = np.array([first[r["id"]] for r in rows]), np.array([views[r["id"]] for r in rows])
    size = [min((wrong[kind == k] == v).sum() for v in (0, 1)) for k in range(kind.max() + 1)]
    types, rng = np.eye(kind.max() + 1)[kind], np.random.default_rng(0)
    pairs = {k: ([], [], {}) for k in range(len(size))}  # type -> wrong facts, right facts, wins per method
    for s in range(1, SPLITS + 1):
        light = np.array([float(r[f"light_{s}"]) for r in rows])
        group = np.array([r[f"group_{s}"] for r in rows])
        for g in np.unique(group):
            light[group == g] = z(light[group == g])  # each group was scored by its own finder
            if shuffled:
                for k in np.unique(kind):
                    here = (group == g) & (kind == k)
                    light[here] = rng.permutation(light[here])
        sure = np.column_stack([types, z(word), z(whole)])
        known = {"sure": sure, "sure+light": np.column_stack([sure, light]), "sure+fame": np.column_stack([sure, z(fame)]),
                 "sure+fame+light": np.column_stack([sure, z(fame), light])}
        marks = {"light": light, "word": -word, "whole": -whole}
        for key, x in known.items():
            marks[key] = np.zeros(len(rows))
            for g in np.unique(group):
                m = LogisticRegression(max_iter=1000).fit(x[group != g], wrong[group != g])
                marks[key][group == g] = m.decision_function(x[group == g])
        for k, (a, b, wins) in pairs.items():
            i, j = np.nonzero((wrong & (kind == k))[:, None] & (~wrong & (kind == k))[None] & (group[:, None] == group[None]))
            a.append(i), b.append(j)
            for key, v in marks.items():
                wins.setdefault(key, []).append((v[i] > v[j]) + (v[i] == v[j]) / 2)
    pairs = [(np.concatenate(a), np.concatenate(b), {q: np.concatenate(v) for q, v in w.items()}) for a, b, w in pairs.values()]
    keys = list(marks)

    def scores(n):
        total, weight = np.zeros(len(keys)), 0
        for (a, b, wins), m in zip(pairs, size):
            w = n[a] * n[b]
            if w.sum():
                total, weight = total + m * np.array([(wins[q] * w).sum() for q in keys]) / w.sum(), weight + m
        return total / weight

    at = {q: i for i, q in enumerate(keys)}
    mid = scores(np.ones(len(rows)))
    again = np.array([scores(np.bincount(rng.integers(len(rows), size=len(rows)), minlength=len(rows))) for _ in range(DRAWS)])

    def gap(p, q):
        low, high = np.percentile(again[:, at[p]] - again[:, at[q]], [2.5, 97.5]) * 100
        return (mid[at[p]] - mid[at[q]]) * 100, low, high

    gain, low, high = gap("sure+light", "sure")
    verdict = "ADDS" if low > 0 else "TAKES AWAY" if high < 0 else "NOT SHOWN"
    show = lambda g: f"{g[0]:+.1f} ({g[1]:+.1f} to {g[2]:+.1f})"
    print(f"| {name} | " + " | ".join(f"{mid[at[q]]:.1%}" for q in ("light", "word", "whole", "sure", "sure+light"))
          + f" | {show((gain, low, high))} | {verdict} | {show(gap('light', 'word'))} | {show(gap('sure+fame+light', 'sure+fame'))} |", flush=True)
    return verdict


if __name__ == "__main__":
    names = ["Model", "Light alone", "First word alone", "Whole answer alone", "Knows the confidence", "Plus the light",
             "Gain, points (95% range)", "Verdict", "Light minus first word", "Gain when page views are known too"]
    print("| " + " | ".join(names) + " |\n|" + " --- |" * len(names))
    verdicts = [test(name, "--shuffled" in sys.argv) for name in MODELS]
    n = verdicts[:6].count("ADDS")
    print(f"\n{n} of 6 PIT-4B models say ADDS. Overall: the light {'adds something' if n >= 4 else 'is not shown to add anything'} beyond confidence.")
