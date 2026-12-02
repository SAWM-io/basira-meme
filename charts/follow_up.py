#!/usr/bin/env python3
"""Render the two figures for the paired MEME pilot published in README.md."""
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, PercentFormatter


ASSETS = Path(__file__).resolve().parents[1] / "assets"
TASKS = ("Exact recall", "Aggregation", "Tracking", "Deletion", "Cascade", "Absence")
DEEP = ((8, 8), (5, 8), (6, 8), (0, 8), (0, 11), (0, 8))
EARLIER = ((8, 8), (6, 8), (5, 8), (3, 8), (0, 11), (0, 8))
CASCADE = ((8, 8), (5, 8), (5, 8), (3, 8), (4, 11), (1, 8))
HELD_OUT_DEEP = ((8, 8), (4, 8), (5, 8), (1, 8), (0, 11), (0, 9))
HELD_OUT_CASCADE = ((8, 8), (2, 8), (6, 8), (1, 8), (4, 11), (0, 9))

BACKGROUND = "#10151d"
TEXT = "#f4f7fb"
SECONDARY = "#bac6d6"
RULE = "#334352"
TRACK = "#273341"
HIGHLIGHT = "#182932"
GREY = "#a3b2c5"
BLUE = "#8ab8fc"
GREEN = "#59e1be"

DEVELOPMENT = (
    ("Deep recall", DEEP, GREY),
    ("Earlier declared-facts SDK", EARLIER, BLUE),
    ("Write-time cascade", CASCADE, GREEN),
)
VALIDATION = (
    ("Deep recall", HELD_OUT_DEEP, GREY),
    ("Write-time cascade", HELD_OUT_CASCADE, GREEN),
)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.facecolor": BACKGROUND,
    "axes.facecolor": BACKGROUND,
    "text.color": TEXT,
    "savefig.facecolor": BACKGROUND,
})


def macro(counts):
    return mean(n / d for n, d in counts)


def base(size, title, subtitle):
    fig = plt.figure(figsize=size)
    fig.text(0.055, 0.924, "SAWM & BASIRA", color=GREEN, fontsize=11, weight="bold", va="center")
    fig.text(0.055, 0.853, title, fontsize=27, weight="bold", va="center")
    fig.text(0.055, 0.790, subtitle, color=SECONDARY, fontsize=12, va="center")
    return fig


def overview_panel(fig, left, title, rows):
    fig.text(left, 0.678, title, fontsize=15, weight="bold", va="center")
    ax = fig.add_axes((left, 0.182, 0.387, 0.442))
    ax.set(xlim=(0, 0.62), ylim=(-0.26, 2.94))
    ax.xaxis.set_major_locator(FixedLocator([0, 0.2, 0.4, 0.6]))
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.set_yticks([])
    ax.tick_params(axis="x", colors=SECONDARY, labelsize=10, length=0, pad=9)
    for spine in ax.spines.values():
        spine.set_visible(False)

    for i, (name, counts, color) in enumerate(rows):
        y = 2.14 - i * 0.94
        score = macro(counts)
        ax.barh(y, 0.6, height=0.18, color=TRACK)
        ax.barh(y, score, height=0.18, color=color)
        ax.text(0, y + 0.29, name, weight="bold" if color == GREEN else "normal",
                fontsize=12, va="center")
        ax.text(0.615, y + 0.27, f"{score:.1%}", ha="right", va="center",
                fontsize=17, weight="bold", color=color)


def save(fig, filename):
    fig.savefig(ASSETS / filename, dpi=160)
    plt.close(fig)


def overview():
    fig = base((11.5, 5.2), "MEME pilot results",
               "Mean of six task scores  ·  gpt-4.1-mini reader  ·  gpt-4o judge")
    overview_panel(fig, 0.055, "Development  ·  8 matched episodes", DEVELOPMENT)
    overview_panel(fig, 0.548, "Validation  ·  8 held-out episodes", VALIDATION)
    fig.add_artist(plt.Line2D([0.497, 0.497], [0.172, 0.71], transform=fig.transFigure,
                              color=RULE, linewidth=1))
    save(fig, "meme-pilot-results.png")


def by_task():
    fig = base((11.5, 6), "MEME scores by task", "Development  ·  8 matched episodes")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")

    columns = (0.25, 0.48, 0.71)
    captions = ("Deep recall", "Earlier declared-facts\nSDK", "Write-time cascade")
    for x, label, (_, _, color) in zip(columns, captions, DEVELOPMENT, strict=True):
        ax.text(x, 0.694, label, color=color, fontsize=12, weight="bold", va="center")

    for i, task in enumerate(TASKS):
        y = 0.602 - i * 0.088
        highlighted = i >= 4
        if highlighted:
            ax.add_patch(Rectangle((0.045, y - 0.035), 0.91, 0.074, color=HIGHLIGHT))
        ax.text(0.055, y, task, color=GREEN if highlighted else TEXT, fontsize=13,
                weight="bold" if highlighted else "normal", va="center")
        for x, (_, rows, color) in zip(columns, DEVELOPMENT, strict=True):
            passed, total = rows[i]
            ax.add_patch(Rectangle((x, y - 0.007), 0.122, 0.014, color=TRACK))
            if passed:
                ax.add_patch(Rectangle((x, y - 0.007), 0.122 * passed / total, 0.014, color=color))
            ax.text(x + 0.137, y, f"{passed}/{total}", color=color, fontsize=13, va="center",
                    weight="bold" if color == GREEN and highlighted else "normal")

    ax.plot([0.055, 0.945], [0.105, 0.105], color=RULE, linewidth=1)
    ax.text(0.055, 0.057, "Held-out episodes", fontsize=12, weight="bold", va="center")
    for x, i in [(0.25, 4), (0.58, 5)]:
        before = "/".join(map(str, HELD_OUT_DEEP[i]))
        after = "/".join(map(str, HELD_OUT_CASCADE[i]))
        ax.text(x, 0.057, f"{TASKS[i]}  {before} → {after}",
                color=GREEN if before != after else SECONDARY, fontsize=12, va="center")
    save(fig, "meme-pilot-by-task.png")


if __name__ == "__main__":
    overview()
    by_task()
