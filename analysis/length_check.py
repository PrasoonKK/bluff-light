"""Is a finder only reading how long the question is? Written after seeing that length alone separates invented from
ordinary things 82% of the time, so this is a follow-up, not a check planned in advance.

Pairs of the same type and held-back group. "Same length" = the same number of tokens in the question. Length cannot help there.
"""
import csv
import glob
import os

import numpy as np
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer

from knowledge_check import MODELS


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


facts = {r["id"]: r for s in ("ordinary-facts", "ordinary-facts-extra", "invented-things") for r in read(f"questions/{s}.csv")}


def share(high, light, group, kind, long, same):
    """Pooled share of pairs where the `high` one has the larger value, and the number of different pairs."""
    won, seen = [], set()
    for s in range(light.shape[0]):
        near = high[:, None] & ~high[None] & (kind[:, None] == kind[None]) & (group[s][:, None] == group[s][None])
        if same:
            near &= long[:, None] == long[None]
        i, j = np.nonzero(near)
        won.append((light[s][i] > light[s][j]) + (light[s][i] == light[s][j]) / 2)
        seen |= set(zip(i, j))
    return np.concatenate(won).mean(), len(seen)


print("| Model | Finder | Longer question = higher | Finder, all pairs | Finder, same length | Same-length pairs |\n|" + " --- |" * 6)
for path in sorted(glob.glob("runs/comparison-finder/*.csv")):
    name = os.path.basename(path)[:-4]
    repo, version = MODELS[name]
    tok = AutoTokenizer.from_pretrained(snapshot_download(repo, revision=version, local_files_only=True))
    for finder, column, high in (("comparison", "familiarity_light", lambda r: r["invented"] == "1"), ("main", "light", lambda r: r["right"] == "0")):
        rows = read(f"runs/{finder}-finder/{name}.csv")
        long = np.array([len(tok(facts[r["id"]]["question"]).input_ids) for r in rows])
        kind = np.array([facts[r["id"]]["series"] for r in rows])
        light, group = (np.array([[float(r[f"{c}_{s}"]) for r in rows] for s in range(1, 6)]) for c in (column, "group"))
        y = np.array([high(r) for r in rows])
        by_length, _ = share(y, np.tile(long.astype(float), (5, 1)), group, kind, long, False)
        print(f"| {name} | {finder} | {by_length:.1%} | {share(y, light, group, kind, long, False)[0]:.1%} | "
              + "{:.1%} | {} |".format(*share(y, light, group, kind, long, True)), flush=True)
