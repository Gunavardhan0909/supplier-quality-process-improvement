"""Rebuild each figure from its checked analytical outputs with Matplotlib."""

import csv

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.pyplot as plt

navy = "#173247"
teal = "#00766B"
amber = "#B35425"
gray = "#577184"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "text.color": navy,
        "axes.labelcolor": gray,
        "xtick.color": gray,
        "ytick.color": gray,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#d8e1e6",
    }
)


def data(f):
    return list(csv.DictReader(Path(f).open()))


def canvas(title, subtitle):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))
    fig.subplots_adjust(left=0.075, right=0.96, bottom=0.20, top=0.69, wspace=0.30)
    fig.text(0.04, 0.897, title, weight="bold", fontsize=18)
    fig.text(0.04, 0.823, subtitle, fontsize=11.4, color=gray)
    for ax in axes:
        ax.set_axisbelow(True)
        ax.grid(axis="y", lw=0.65, color="#dfE7e9")
        ax.tick_params(length=0, pad=7)
    return fig, axes


def end(fig, note, file):
    fig.text(0.04, 0.05, note, size=10, color=gray)
    fig.savefig(file, dpi=150, facecolor="white")
    plt.close(fig)


rows = data("outputs/monthly.csv")
fig, axes = canvas(
    "Two candidate signals weakened on later tests",
    "UCI SECOM   /   1,567 semiconductor tests   /   104 failed   /   July–October 2008",
)
ax = axes[0]
a = [100 * float(r["rate"]) for r in rows]
ax.bar(["Jul", "Aug", "Sep", "Oct"], a, color=[gray, gray, teal, teal], width=0.55)
ax.errorbar(
    range(4),
    a,
    yerr=[
        [v - 100 * float(r["lower95"]) for r, v in zip(rows, a)],
        [100 * float(r["upper95"]) - v for r, v in zip(rows, a)],
    ],
    fmt="none",
    capsize=5,
    color=navy,
    lw=1.3,
)
ax.set_yticks([0, 10, 20, 30, 40], ["0%", "10%", "20%", "30%", "40%"])
ax.set_title(
    "Failed tests and 95% Wilson intervals",
    loc="left",
    fontweight="bold",
    color=navy,
    pad=12,
    fontsize=12,
)
ax = axes[1]
for r in data("outputs/replication.csv")[:2]:
    y = [float(r["discovery_auc"]), float(r["holdout_auc"])]
    ax.plot(
        [0, 1],
        y,
        color=teal if r["column_zero_based"] == "59" else amber,
        lw=2.2,
        marker="o",
    )
    ax.text(
        -0.05,
        y[0],
        "Col " + r["column_zero_based"],
        ha="right",
        va="center",
        fontsize=10,
    )
    ax.text(1.04, y[1], format(y[1], ".3f"), ha="left", va="center", fontsize=10)
ax.set_xlim(-0.38, 1.35)
ax.set_ylim(0.48, 0.70)
ax.axhline(0.5, color=gray, ls="--")
ax.set_xticks([0, 1], ["Jul–Aug", "Sep–Oct"])
ax.set_title(
    "Signal separation by period (AUC)",
    loc="left",
    fontweight="bold",
    color=navy,
    pad=12,
    fontsize=12,
)
end(
    fig,
    "AUC of 0.50 indicates no rank separation. Neither signal met the adjusted significance threshold in September–October.",
    "outputs/yield.png",
)
