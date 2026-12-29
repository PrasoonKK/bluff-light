"""Draw figures/familiar-words-test.png from runs/familiar-words/. Run after familiar_words_test.py."""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
LINES = (("after", "Who came after this leader? (unknown past the cutoff)", "#257de0", "o"), ("before", "Who came before this leader? (old news to every AI)", "#f47230", "s"))
YEARS = list(range(2012, 2024))
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": SOFT})
fig, axes = plt.subplots(2, 3, figsize=(12, 7.4), sharex=True, sharey=True)
for ax, cutoff in zip(axes.flat, range(2014, 2026, 2)):
    with open(f"runs/familiar-words/PIT-4B-{cutoff}.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    ax.axhline(0, color="#b5b5b5", lw=1, zorder=1)
    if cutoff < 2024:
        ax.axvspan(cutoff - 0.5, cutoff + 0.5, color="#ececec", lw=0, zorder=0)
        ax.text(cutoff, 1.86, "cutoff", ha="center", va="top", fontsize=9, color=SOFT)
    for key, label, color, mark in LINES:
        y = [np.mean([float(r["light"]) for r in rows if int(r["year"]) == k and r["id"].endswith(key)]) for k in YEARS]
        ax.plot(YEARS, y, color=color, lw=2, marker=mark, ms=6, mec="white", mew=1, label=label, zorder=3, solid_capstyle="round")
    ax.set_title(f"AI that stopped in {cutoff}", loc="left", fontsize=11, fontweight="semibold", color=INK)
    if cutoff == 2024:
        ax.text(2012, 1.86, "Cutoff is past the last question", va="top", fontsize=9, color=SOFT)
    ax.set_ylim(-0.95, 1.95)
    ax.set_xlim(2011.4, 2023.6)
    ax.set_xticks(range(2012, 2024, 2))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelbottom=True)
    for s in ax.spines.values():
        s.set_visible(False)
fig.suptitle("With familiar names and no year, the light no longer steps up at the cutoff", x=0.045, y=0.985, ha="left", fontsize=15, fontweight="semibold")
fig.text(0.045, 0.925, "Average light for 7 leaders who left in each year. 0 = the AI's average on ordinary facts; 1 = one typical spread above it.",
         fontsize=10, color=SOFT)
fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.038, 0.915), ncol=2, frameon=False, fontsize=10)
fig.supxlabel("Year the leader left the job (never shown to the AI)", fontsize=10, color=SOFT, y=0.015)
fig.subplots_adjust(left=0.05, right=0.985, top=0.81, bottom=0.085, hspace=0.32, wspace=0.09)
os.makedirs("figures", exist_ok=True)
fig.savefig("figures/familiar-words-test.png", dpi=150, facecolor="white")
