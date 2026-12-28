"""Generate the README's rotation figure from the preserved trial data.

Requires matplotlib. Run from any working directory:
    python experiments/plot_rotations.py
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "experiments/data/rotation_trials.csv").open(
    encoding="utf-8", newline=""
) as file:
    records = list(csv.DictReader(file))

trials = [int(row["trial"]) for row in records]
angles = [float(row["reported_deg"]) for row in records]
targets = [float(row["target_deg"]) for row in records]

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.linewidth": 0.8,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
})
fig, ax = plt.subplots(figsize=(8.0, 3.65), constrained_layout=True)
ax.plot(
    trials, targets, "--", color="#555555", linewidth=1.25,
    label="Requested angle (90°)",
)
ax.plot(
    trials, angles, "o", color="#254D73", linewidth=1.65,
    markersize=5.3, markerfacecolor="white", markeredgewidth=1.35,
    label="Reported angle", zorder=3,
)
ax.set(xlabel="Trial", ylabel="Rotation angle (°)", xticks=trials,
       xlim=(0.65, 10.35), ylim=(85, 101), yticks=[86, 90, 94, 98])
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#DFE3E7", linewidth=0.55)
ax.set_axisbelow(True)
for trial, angle in zip(trials, angles):
    # Put the two below-target labels below their points, away from the target line.
    dy = -9 if angle < 90 else 6
    ax.annotate(f"{angle:.0f}°", (trial, angle), xytext=(0, dy),
                textcoords="offset points", ha="center",
                va="top" if dy < 0 else "bottom", fontsize=9, color="#172435")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.08),
          ncol=2, frameon=False, fontsize=9, columnspacing=1.6)
output = ROOT / "images/readme/rotation_accuracy.png"
output.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(output, dpi=200, bbox_inches="tight", pad_inches=0.12)
plt.close(fig)
print(output)
