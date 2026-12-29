"""Optional figure. Run from the molding directory after monitor.py."""

import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

with Path("results/reference_chart.csv").open() as f:
    rows = list(csv.DictReader(f))
fig, ax = plt.subplots(figsize=(11.6, 4.3))
fig.subplots_adjust(left=0.08, right=0.975, top=0.77, bottom=0.23)
navy = "#193449"
teal = "#00726c"
orange = "#b24312"
fig.text(
    0.047,
    0.88,
    "The reference period already contains 13 unusual readings",
    size=17,
    color=navy,
    weight="bold",
)
fig.text(
    0.047,
    0.808,
    "Lower workpiece weight   /   Reference 03   /   June 13, 2024   /   Source units",
    size=10,
    color=navy,
)
for k in ["lcl", "ucl", "center"]:
    ax.axhline(
        float(rows[0][k]), color=teal if k != "center" else "#92aab4", lw=1.2, ls="--"
    )
ax.axvspan(5041, 5291.5, color="#f0f3f5")
for name, col, size in [("Within", navy, 5), ("Signal", orange, 22)]:
    group = [r for r in rows if r["status"] == name]
    ax.scatter(
        [int(r["cycle"]) for r in group],
        [float(r["weight"]) for r in group],
        s=size,
        c=col,
        alpha=0.9,
        zorder=3,
    )
ax.set_xlim(5041, 5805)
ax.text(
    0.015, 0.06, "First 250 cycles", color=navy, transform=ax.transAxes, weight="bold"
)
ax.text(
    0.39,
    0.06,
    "Later 513 cycles   /   4 additional signals",
    color=navy,
    transform=ax.transAxes,
    weight="bold",
)
ax.set_ylim(
    min(float(r["weight"]) for r in rows if r["weight"]) - 0.05,
    max(float(r["weight"]) for r in rows if r["weight"]) + 0.015,
)
ax.tick_params(length=0, labelsize=9, colors=navy)
for s in ax.spines.values():
    s.set_visible(False)
fig.text(
    0.048,
    0.062,
    "Cycle ID along the horizontal axis. Orange points cross provisional limits. Eight zero weights are excluded and remain in the case log.",
    color=navy,
    fontsize=10,
)
fig.savefig("results/weight.png", dpi=125)
