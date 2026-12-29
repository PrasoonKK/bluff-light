"""Teaching test, recalculated from the saved states without using teach.py, plus a look the rule did not ask for.

python analysis/teaching_recheck.py

The second part was written AFTER the result was known. It decides nothing.
"""
import csv
import json

import numpy as np
import torch
from safetensors import safe_open
from safetensors.torch import load_file

AIS, GROUPS, NAMES = (2014, 2016, 2018), ("fact", "name", "nothing"), ("light", "familiarity", "doubt_first")


def rows_of(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def measure(n, x, words):
    out = []
    for kind in ("main", "comparison"):
        g = {k: v.double() for k, v in load_file(f"finders/{kind}-PIT-4B-{n}.safetensors").items()}
        h = x[:, int(g["layer"][0]) - 1].double()
        out.append(((h - g["mean"]) / g["spread"] * g["weights"]).sum(1) + g["bias"][0])
    last = x[:, -1].float()
    last = last / last.pow(2).mean(-1, keepdim=True).sqrt()
    logits = last @ words.T
    out.append((logits.logsumexp(-1) - logits.max(-1).values).double())
    return torch.stack(out).numpy()


def collect():
    data = {}
    for n in AIS:
        with safe_open(f"models/teaching/PIT-4B-{n}.safetensors", "pt") as f:
            words = f.get_tensor("lm_head.weight").float()
        facts = [r["id"] for s in ("ordinary-facts", "ordinary-facts-extra") for r in rows_of(f"questions/{s}.csv")]
        with safe_open(f"states/PIT-4B-{n}.safetensors", "pt") as f:
            place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
            base = measure(n, f.get_tensor("states")[[place[q] for q in facts]], words)
        worst = np.zeros(3)
        for k in (1, 2, 3):
            rows = rows_of(f"runs/teaching/PIT-4B-{n}-{k}.csv")
            m = (measure(n, load_file(f"states/teaching-PIT-4B-{n}-{k}.safetensors")["states"], words) - base.mean(1)[:, None]) / base.std(1)[:, None]
            worst = np.maximum(worst, abs(m - np.array([[float(r[c]) for r in rows] for c in NAMES])).max(1))
            for i, r in enumerate(rows):
                data[n, k, r["id"]] = (r["group"], int(r["right"]), m[:, i])
            o = [(int(r["right"]), m[0, i]) for i, r in enumerate(rows) if r["group"] == "ordinary"]
            pairs = [(a > b) + (a == b) / 2 for x, a in o if not x for y, b in o if y]
            print(f"{n} teaching {k}: ordinary right {sum(x for x, _ in o)}, light ranks wrong above right {np.mean(pairs):.2%}")
        print(f"{n}: largest difference from the saved scores (light, familiarity, doubt): {worst.round(5)}")
    return data


def main():
    data = collect()
    films = {}
    for (n, k, q), (g, ok, m) in data.items():
        if g != "ordinary":
            films.setdefault((n, q), {})[g] = (ok, m)
    assert all(set(v) == set(GROUPS) for v in films.values())
    keys = list(films)
    val = np.array([[films[key][g][1] for g in GROUPS] for key in keys])  # [film, group, measure]
    ok = np.array([[films[key][g][0] for g in GROUPS] for key in keys])
    ai = np.array([key[0] for key in keys])
    ids = np.array([key[1] for key in keys])
    drop = val[:, 2:] - val[:, :2]  # [film, (fact, name), measure]

    every = np.mean([drop[ai == n].mean(0) for n in AIS], 0)
    print("\nBy the rule's sums: fall for the fact", every[0].round(3), "for the name", every[1].round(3), "share", (every[1] / every[0]).round(3))
    print("films right:", {n: ok[ai == n].mean(0).round(3).tolist() for n in AIS})

    print("\nNOT PART OF THE RULE. Split by whether the AI could say the director after the fact lessons")
    unique, rng = sorted(set(ids)), np.random.default_rng(0)
    where = [np.flatnonzero(ids == q) for q in unique]  # the same film stays together for all AIs
    for label, pick in (("learned", ok[:, 0] == 1), ("lessons given, not learned", ok[:, 0] == 0)):
        print(f"\n{label}: {pick.sum()} film-and-AI pairs", {n: int((pick & (ai == n)).sum()) for n in AIS})
        d, draws = drop[pick].mean(0), []
        for _ in range(2000):
            i = np.concatenate([where[j] for j in rng.integers(len(where), size=len(where))])
            draws.append(drop[i[pick[i]]].mean(0))
        draws = np.array(draws)
        lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
        slo, shi = np.percentile(draws[:, 1] / draws[:, 0], [2.5, 97.5], axis=0)
        elo, ehi = np.percentile(draws[:, 0] - draws[:, 1], [2.5, 97.5], axis=0)
        for j, m in enumerate(NAMES):
            print(f"  {m}: fact {d[0, j]:.2f} ({lo[0, j]:.2f} to {hi[0, j]:.2f}), name {d[1, j]:.2f} ({lo[1, j]:.2f} to {hi[1, j]:.2f}), "
                  f"extra for the fact {d[0, j] - d[1, j]:.2f} ({elo[j]:.2f} to {ehi[j]:.2f}), share {d[1, j] / d[0, j]:.0%} ({slo[j]:.0%} to {shi[j]:.0%})")
        for n in AIS:
            e = drop[pick & (ai == n)].mean(0)
            print(f"    {n}: light fact {e[0, 0]:.2f} name {e[1, 0]:.2f}")


if __name__ == "__main__":
    main()
