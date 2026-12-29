"""Draw figures/teaching-test.png from runs/teaching/. Run after teach.py."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
MEASURES = (("light", "The light"), ("familiarity", "Familiarity"), ("doubt_first", "First-word doubt"))
BARS = ((0, "Taught the film and its director", "#257de0"), (1, "Taught the film's name only", "#f47230"))
GROUPS = ("fact", "name", "nothing")
films = {}
for n in (2014, 2016, 2018):
    for k in (1, 2, 3):
        with open(f"runs/teaching/PIT-4B-{n}-{k}.csv", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["group"] != "ordinary":
                    films.setdefault((n, r["id"]), {})[r["group"]] = r
keys = list(films)
val = np.array([[[float(films[q][g][m]) for m, _ in MEASURES] for g in GROUPS] for q in keys])
drop, right = val[:, 2:] - val[:, :2], np.array([films[q]["fact"]["right"] == "1" for q in keys])
ai, ids = np.array([q[0] for q in keys]), np.array([q[1] for q in keys])
where, rng = [np.flatnonzero(ids == q) for q in sorted(set(ids))], np.random.default_rng(0)


def average(i, by_ai):
    return np.mean([drop[i[ai[i] == n]].mean(0) for n in (2014, 2016, 2018)], 0) if by_ai else drop[i].mean(0)


plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": INK, "ytick.color": SOFT})
fig, axes = plt.subplots(1, 2, figsize=(11, 5.8), sharey=True)
panels = ((f"All {len(keys)} film-and-AI pairs (the locked test)", "Verdict: cannot tell. The AI learned the director in only 75 of them", np.ones(len(keys), bool), True),
          (f"Only the {right.sum()} pairs where the AI learned the director", "Chosen after seeing the result, so a clue, not proof", right, False))
for ax, (title, note, pick, by_ai) in zip(axes, panels):
    now = average(np.flatnonzero(pick), by_ai)
    again = []
    for _ in range(2000):
        i = np.concatenate([where[j] for j in rng.integers(len(where), size=len(where))])
        again.append(average(i[pick[i]], by_ai))
    lo, hi = np.percentile(again, [2.5, 97.5], axis=0)
    for g, label, color in BARS:
        x = np.arange(3) + (g - 0.5) * 0.36
        ax.bar(x, now[g], width=0.33, color=color, label=label, zorder=2)
        ax.vlines(x, lo[g], hi[g], color=INK, lw=1.2, zorder=3)
        for a, b, top in zip(x, now[g], hi[g]):
            ax.text(a, top + 0.03, f"{b:.2f}", ha="center", va="bottom", fontsize=10)
    ax.set_title(title, loc="left", fontsize=11, fontweight="semibold", pad=24)
    ax.text(0, 1.025, note, transform=ax.transAxes, fontsize=9.5, color=SOFT)
    ax.set_xticks(range(3), [m for _, m in MEASURES])
    ax.set_ylim(0, 1.6)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_ylabel("How far it falls below untaught films")
fig.suptitle("Seeing a film's name alone turns the light down, but knowing the answer turns it down further", x=0.045, y=0.98, ha="left", fontsize=14, fontweight="semibold")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.038, 0.935), ncol=2, frameon=False)
fig.text(0.045, 0.02, "Thin lines: 95% ranges from drawing the films again 2,000 times. 1 = one typical spread among ordinary facts.", fontsize=9, color=SOFT)
fig.subplots_adjust(left=0.065, right=0.985, top=0.755, bottom=0.13, wspace=0.07)
fig.savefig("figures/teaching-test.png", dpi=150, facecolor="white")
