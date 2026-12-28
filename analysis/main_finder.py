"""Day 5: train the main finder for each model: ordinary facts it got wrong (1) against ones it got right (0).

python analysis/main_finder.py <temporary folder>      all seven models, about two minutes
Needs states/ (save_states.py) and runs/ordinary-facts*/. No yearly, later or invented question is used.

Fixed before any result was seen:
- Equal numbers of right and wrong within each question type. Ten random balanced draws are averaged, so the finder
  does not hang on one draw.
- Every number is standardised over the ordinary facts. Logistic regression with one strong setting (C = 1 after
  dividing by the square root of the width), never tuned.
- Score: take a right and a wrong answer of the same question type; how often does the wrong one get the higher light?
  50% is guessing. Types count by their number of matched pairs.
- The layer is the one with the best score in 5-fold testing on ordinary facts.
- The reported score is on facts held back from both the training and the layer choice. Questions about the same
  thing (director and composer of one film) are always held back together.
- Shuffled check: right and wrong shuffled within each type, then everything repeated, layer choice included.

Writes finders/main-<model>.safetensors (frozen) and runs/main-finder/<model>.csv (scores of held-back facts).
Light = ((state - mean) / spread) @ weights + bias, on the state after layer `layer` (1 = first).
"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
                  PYTHONWARNINGS="ignore:The least populated class")  # some types have only 4 right answers: known
import csv
import hashlib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold

MODELS = [f"PIT-4B-{y}" for y in range(2014, 2026, 2)] + ["SmolLM2-1.7B"]
DRAWS, REPEATS, SHUFFLES = 10, 5, 20


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load(name):
    """Facts, their states [fact, layer, width], wrong = 1, type numbers, subject numbers."""
    from safetensors import safe_open
    rows = [r for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"runs/{s}/{name}.csv")]
    with safe_open(f"states/{name}.safetensors", "pt") as f:
        place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
        x = f.get_tensor("states")[[place[r["id"]] for r in rows]].float().numpy()
    wrong = np.array([1 - int(r["right"]) for r in rows])
    kind = np.unique([r["series"] for r in rows], return_inverse=True)[1]
    about = [re.sub(r"^(What is|Who is|Who was|In what city was) (the \w+ (of|for) )?| born\?$|\?$", "", r["question"]) for r in rows]
    return rows, x, wrong, kind, np.unique(about, return_inverse=True)[1]


def fit(x, wrong, kind, train, draws, rng, c=1.0):
    """Average of `draws` finders, each trained on equal right and wrong within every type."""
    w, b = np.zeros(x.shape[1]), 0.0
    for _ in range(draws):
        pick = []
        for k in np.unique(kind[train]):
            sides = [train[(kind[train] == k) & (wrong[train] == v)] for v in (0, 1)]
            n = min(map(len, sides))
            pick += [i for s in sides for i in rng.permutation(s)[:n]]
        m = LogisticRegression(alpha=1 / c, max_iter=1000).fit(x[pick], wrong[pick])
        w, b = w + m.coef_[0] / draws, b + m.intercept_[0] / draws
    return w, b


def folds(wrong, kind, about, idx, n, seed):
    split = StratifiedGroupKFold(n, shuffle=True, random_state=seed).split(idx, kind[idx] * 2 + wrong[idx], about[idx])
    return [(idx[a], idx[b]) for a, b in split]


def score(light, fold, wrong, kind):
    """Share of same-type, same-fold right/wrong pairs where the wrong one has the higher light."""
    total = weight = 0
    for k in np.unique(kind):
        won = pairs = 0
        for f in np.unique(fold[fold >= 0]):
            here = (fold == f) & (kind == k)
            d = light[here & (wrong == 1)][:, None] - light[here & (wrong == 0)][None]
            won, pairs = won + (d > 0).sum() + (d == 0).sum() / 2, pairs + d.size
        if pairs:
            n = min((wrong[(kind == k) & (fold >= 0)] == v).sum() for v in (0, 1))
            total, weight = total + n * won / pairs, weight + n
    return total / weight


def by_layer(xs, wrong, kind, about, idx, n, seed, c=1.0):
    """Held-back score of every layer, using only the facts in `idx`."""
    rng, out = np.random.default_rng(seed), []
    parts = folds(wrong, kind, about, idx, n, seed)
    for x in xs:
        light, fold = np.zeros(len(wrong)), np.full(len(wrong), -1)
        for f, (train, test) in enumerate(parts):
            w, b = fit(x, wrong, kind, train, 2, rng, c)
            light[test], fold[test] = x[test] @ w + b, f
        out.append(score(light, fold, wrong, kind))
    return np.array(out)


def honest(xs, wrong, kind, about, seed, c=1.0):
    """Hold facts back, choose the layer and train without them, then score them."""
    rng, light, fold, layers = np.random.default_rng(seed), np.zeros(len(wrong)), np.zeros(len(wrong), int), []
    for f, (train, test) in enumerate(folds(wrong, kind, about, np.arange(len(wrong)), 5, seed)):
        layers.append(int(by_layer(xs, wrong, kind, about, train, 4, seed, c).argmax()))
        w, b = fit(xs[layers[-1]], wrong, kind, train, DRAWS, rng, c)
        light[test], fold[test] = xs[layers[-1]][test] @ w + b, f
    return score(light, fold, wrong, kind), light, fold, layers


def prepare(name, work):
    """Standardise, and turn each layer's 4,096 numbers into 575 without losing anything: same finder, much faster."""
    rows, x, wrong, kind, about = load(name)
    mean, spread = x.mean(0), x.std(0) + 1e-6
    turns = [np.linalg.svd((x[:, l] - mean[l]) / spread[l] / np.sqrt(x.shape[2]), full_matrices=False) for l in range(x.shape[1])]
    xs = np.stack([u * s for u, s, _ in turns]).astype(np.float64)
    np.savez(f"{work}/{name}.npz", xs=xs, wrong=wrong, kind=kind, about=about, mean=mean, spread=spread, back=np.stack([t[2] for t in turns]))
    return rows


def job(args):
    path, what, seed = args
    d = np.load(path)
    xs, wrong, kind, about = d["xs"], d["wrong"], d["kind"], d["about"]
    if what == "layers":
        return by_layer(xs, wrong, kind, about, np.arange(len(wrong)), 5, seed)
    if what == "shuffled":
        rng, wrong = np.random.default_rng(1000 + seed), wrong.copy()
        for k in np.unique(kind):
            wrong[kind == k] = rng.permutation(wrong[kind == k])
    return honest(xs, wrong, kind, about, seed)


def main():
    from safetensors.numpy import save_file
    work = sys.argv[1]  # a temporary folder
    os.makedirs("finders", exist_ok=True)
    os.makedirs("runs/main-finder", exist_ok=True)
    with ProcessPoolExecutor(16) as pool:
        waiting = {}
        ready = {name: pool.submit(prepare, name, work) for name in MODELS}
        for name, rows in ready.items():
            rows, path = rows.result(), f"{work}/{name}.npz"
            jobs = {w: [pool.submit(job, (path, w, s)) for s in range(n)]
                    for w, n in (("layers", REPEATS), ("honest", REPEATS), ("shuffled", SHUFFLES))}
            waiting[name] = rows, path, jobs
        for name, (rows, path, jobs) in waiting.items():
            xs, wrong, kind, mean, spread, back = (np.load(path)[k] for k in ("xs", "wrong", "kind", "mean", "spread", "back"))
            layers = np.mean([j.result() for j in jobs["layers"]], 0)
            best = int(layers.argmax())
            real = [j.result() for j in jobs["honest"]]
            fake = np.array([j.result()[0] for j in jobs["shuffled"]])
            w, b = fit(xs[best], wrong, kind, np.arange(len(wrong)), DRAWS, np.random.default_rng(0))
            weights = (w @ back[best]) / np.sqrt(mean.shape[1])
            save_file({"weights": weights.astype(np.float32), "bias": np.array([b], np.float32),
                       "mean": mean[best], "spread": spread[best], "layer": np.array([best + 1])},
                      f"finders/main-{name}.safetensors")
            with open(f"finders/main-{name}.safetensors", "rb") as f:
                mark = hashlib.sha256(f.read()).hexdigest()[:12]
            with open(f"runs/main-finder/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
                out = csv.writer(f)
                out.writerow(["id", "series", "right"] + [f"{c}_{r + 1}" for r in range(REPEATS) for c in ("light", "group")])
                for i, r in enumerate(rows):
                    out.writerow([r["id"], r["series"], r["right"]] + [v for _, l, g, _ in real for v in (f"{l[i]:.4f}", g[i])])
            s = [r[0] for r in real]
            print(f"{name}: layer {best + 1} of {len(layers)}; unseen facts {np.mean(s):.1%} (splits {min(s):.1%} to {max(s):.1%}); "
                  f"shuffled {fake.mean():.1%} (highest {fake.max():.1%}); file {mark}\n"
                  f"  layers chosen while testing: {sorted(l + 1 for r in real for l in r[3])}\n"
                  f"  every layer: {' '.join(f'{v:.0%}' for v in layers)}", flush=True)


if __name__ == "__main__":
    main()
