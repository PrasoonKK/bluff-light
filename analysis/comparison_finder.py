"""Day 5: train the comparison finder for each model: invented things (1) against ordinary facts (0). Familiarity.

python analysis/comparison_finder.py <temporary folder>      all seven models
Run after main_finder.py; uses the same settings, balancing, layer choice and scoring, with these differences:
- 120 invented things (15 per question type) against as many ordinary facts of each type, right or wrong alike.
- Facts are held back in the same five groups as in main_finder.py, so both finders can be compared on every fact.

Rule for comparing the two finders, written and saved to GitHub on 29 Dec 2026 before any result was seen:
- Familiarity alone: how often the comparison finder ranks a wrong ordinary answer above a right one of the same type.
- Does the main finder add to familiarity? Logistic regression on question type and familiarity, with and without the
  main finder's light; learned on four groups, scored on the fifth; 95% range from drawing facts again 2,000 times.
- ADDS: whole range above zero. "More than familiarity" only if at least 4 of the 6 PIT-4B models say ADDS.
  SmolLM2 is reported beside it. Not a pass mark of the plan.
Nothing changes in the main finder. No yearly or later question is used, and invented things have no right answer.

Writes finders/comparison-<model>.safetensors (frozen) and runs/comparison-finder/<model>.csv (held-back scores).
"""
import csv
import hashlib
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

from main_finder import DRAWS, MODELS, REPEATS, SHUFFLES, by_layer, fit, read, score  # first: sets one thread each
import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression


def prepare(name, work):
    from safetensors import safe_open
    old = read(f"runs/main-finder/{name}.csv")
    text = {r["id"]: r["question"] for s in ("ordinary-facts", "ordinary-facts-extra", "invented-things") for r in read(f"questions/{s}.csv")}
    new = read("questions/invented-things.csv")
    ids = [r["id"] for r in old + new]
    with safe_open(f"states/{name}.safetensors", "pt") as f:
        place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
        x = f.get_tensor("states")[[place[q] for q in ids]].float().numpy()
    names = {t: i for i, t in enumerate(sorted({r["series"] for r in old}))}
    kind = np.array([names[r["series"]] for r in old + new])
    made_up = np.array([0] * len(old) + [1] * len(new))
    about = [re.sub(r"^(What is|Who is|Who was|In what city was) (the \w+ (of|for) )?| born\?$|\?$", "", text[q]) for q in ids]
    groups = np.zeros((REPEATS, len(ids)), int)
    for r in range(REPEATS):
        groups[r, :len(old)] = [int(q[f"group_{r + 1}"]) for q in old]
        rng = np.random.default_rng(r)
        for k in names.values():  # three invented things of each type in every group
            here = np.nonzero((kind == k) & (made_up == 1))[0]
            groups[r, rng.permutation(here)] = np.arange(len(here)) % 5
    mean, spread = x.mean(0), x.std(0) + 1e-6
    turns = [np.linalg.svd((x[:, l] - mean[l]) / spread[l] / np.sqrt(x.shape[2]), full_matrices=False) for l in range(x.shape[1])]
    np.savez(f"{work}/c-{name}.npz", xs=np.stack([u * s for u, s, _ in turns]).astype(np.float64), y=made_up, kind=kind, ids=ids,
             about=np.unique(about, return_inverse=True)[1], groups=groups, mean=mean, spread=spread, back=np.stack([t[2] for t in turns]),
             long=[len(text[q]) for q in ids])


def job(args):
    path, what, seed = args
    d = np.load(path)
    xs, y, kind, about, group = d["xs"], d["y"], d["kind"], d["about"], d["groups"][seed % REPEATS]
    if what == "layers":
        return by_layer(xs, y, kind, about, np.arange(len(y)), 5, seed)
    rng = np.random.default_rng(seed)
    if what == "shuffled":
        y = y.copy()
        for k in np.unique(kind):
            y[kind == k] = np.random.default_rng(1000 + seed * 10 + k).permutation(y[kind == k])
    light, layers = np.zeros(len(y)), []
    for g in range(5):
        train, test = np.nonzero(group != g)[0], np.nonzero(group == g)[0]
        layers.append(int(by_layer(xs, y, kind, about, train, 4, seed).argmax()))
        w, b = fit(xs[layers[-1]], y, kind, train, DRAWS, rng)
        light[test] = xs[layers[-1]][test] @ w + b
    return score(light, group, y, kind), light, group, layers


def compare(name, familiar, groups):
    """Both finders on the ordinary facts: familiarity alone, main alone, together, gain with its range, likeness."""
    rows = read(f"runs/main-finder/{name}.csv")
    n, wrong = len(rows), np.array([r["right"] == "0" for r in rows])
    kind = np.unique([r["series"] for r in rows], return_inverse=True)[1]
    size = np.array([min((wrong[kind == k] == v).sum() for v in (0, 1)) for k in range(kind.max() + 1)])
    types, got, alike = np.eye(kind.max() + 1)[kind], [[] for _ in size], []
    for s in range(REPEATS):
        g, f = groups[s][:n], familiar[s][:n].copy()
        m = np.array([float(r[f"light_{s + 1}"]) for r in rows])
        for u in range(5):
            for v in (f, m):
                v[g == u] = (v[g == u] - v[g == u].mean()) / v[g == u].std()
        both = {}
        for key, x in (("f", np.column_stack([types, f])), ("fm", np.column_stack([types, f, m]))):
            both[key] = np.zeros(n)
            for u in range(5):
                both[key][g == u] = LogisticRegression(max_iter=1000).fit(x[g != u], wrong[g != u]).decision_function(x[g == u])
        alike += [np.average([spearmanr(f[kind == k], m[kind == k])[0] for k in range(len(size))], weights=size)]
        for k in range(len(size)):
            i, j = np.nonzero((wrong & (kind == k))[:, None] & (~wrong & (kind == k))[None] & (g[:, None] == g[None]))
            got[k].append((i, j, np.array([(v[i] > v[j]) + (v[i] == v[j]) / 2 for v in (f, m, both["f"], both["fm"])])))
    got = [(np.concatenate([a for a, _, _ in v]), np.concatenate([b for _, b, _ in v]), np.concatenate([c for _, _, c in v], 1)) for v in got]

    def scores(c):
        w = [c[i] * c[j] for i, j, _ in got]
        ok = [k for k in range(len(size)) if w[k].sum()]
        return np.average([(got[k][2] * w[k]).sum(1) / w[k].sum() for k in ok], axis=0, weights=size[ok])

    rng = np.random.default_rng(0)
    again = np.array([scores(np.bincount(rng.integers(n, size=n), minlength=n)) for _ in range(2000)])
    low, high = np.percentile(again[:, 3] - again[:, 2], [2.5, 97.5])
    return scores(np.ones(n)), low, high, np.mean(alike)


def main():
    from safetensors.numpy import save_file
    work = sys.argv[1]
    os.makedirs("runs/comparison-finder", exist_ok=True)
    with ProcessPoolExecutor(16) as pool:
        list(pool.map(prepare, MODELS, [work] * len(MODELS)))
        jobs = {n: {w: [pool.submit(job, (f"{work}/c-{n}.npz", w, s)) for s in range(c)]
                    for w, c in (("layers", REPEATS), ("honest", REPEATS), ("shuffled", SHUFFLES))} for n in MODELS}
        versus, one, two = {}, [], []
        for name in MODELS:
            d = np.load(f"{work}/c-{name}.npz")
            y, kind, ids = d["y"], d["kind"], d["ids"]
            layers = np.mean([j.result() for j in jobs[name]["layers"]], 0)
            best = int(layers.argmax())
            real = [j.result() for j in jobs[name]["honest"]]
            fake = np.array([j.result()[0] for j in jobs[name]["shuffled"]])
            w, b = fit(d["xs"][best], y, kind, np.arange(len(y)), DRAWS, np.random.default_rng(0))
            path = f"finders/comparison-{name}.safetensors"
            save_file({"weights": ((w @ d["back"][best]) / np.sqrt(d["mean"].shape[1])).astype(np.float32), "bias": np.array([b], np.float32),
                       "mean": d["mean"][best], "spread": d["spread"][best], "layer": np.array([best + 1])}, path)
            with open(path, "rb") as f:
                mark = hashlib.sha256(f.read()).hexdigest()[:12]
            with open(f"runs/comparison-finder/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
                out = csv.writer(f)
                out.writerow(["id", "invented"] + [f"{c}_{r + 1}" for r in range(REPEATS) for c in ("familiarity_light", "group")])
                out.writerows([q, y[i]] + [v for _, l, g, _ in real for v in (f"{l[i]:.4f}", g[i])] for i, q in enumerate(ids))
            s = [r[0] for r in real]
            length = score(d["long"].astype(float), np.zeros(len(y), int), y, kind)
            one.append(f"| {name} | {best + 1} of {len(layers)} | {np.mean(s):.1%} ({min(s):.1%} to {max(s):.1%}) | {fake.mean():.1%} ({fake.max():.1%}) "
                       f"| {max(length, 1 - length):.1%} | {mark} |")
            two.append(f"{name}: " + " ".join(f"{v:.0%}" for v in layers))
            versus[name] = pool.submit(compare, name, [r[1] for r in real], [r[2] for r in real])
        print("| Model | Frozen layer | Invented against ordinary, unseen (five splits) | Shuffled, average (highest of 20) | Question length alone | File fingerprint |\n"
              "|" + " --- |" * 6 + "\n" + "\n".join(one) + "\n\nEvery layer:\n" + "\n".join(two))
        print("\n| Model | Familiarity alone | Main finder alone | Type and familiarity | Plus the main finder | Gain, points (95% range) | Verdict | Likeness of the two lights |\n|" + " --- |" * 8)
        yes = 0
        for name, r in versus.items():
            m, low, high, alike = r.result()
            verdict = "ADDS" if low > 0 else "TAKES AWAY" if high < 0 else "NOT SHOWN"
            yes += verdict == "ADDS" and name.startswith("PIT")
            print(f"| {name} | " + " | ".join(f"{v:.1%}" for v in m) + f" | {(m[3] - m[2]) * 100:+.1f} ({low * 100:+.1f} to {high * 100:+.1f}) | {verdict} | {alike:.2f} |")
        print(f"\n{yes} of 6 PIT-4B models say ADDS: the main finder is {'' if yes >= 4 else 'not shown to be '}more than familiarity.")


if __name__ == "__main__":
    main()
