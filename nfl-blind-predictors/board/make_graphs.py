"""Make the display board graphs as print-ready PNG files (300 dpi).

Usage:
    python board/make_graphs.py

Reads the results files, so run it again after new weeks are scored.
Writes board/graph1_accuracy.png, board/graph2_which_data.png and
board/graph3_live_season.png.
"""

import csv
import os
from decimal import ROUND_HALF_UP, Decimal

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(os.path.dirname(HERE), "results")

BLUE = "#1f5fa8"
ORANGE = "#d9730d"
GRAY = "#7a7a7a"
INK = "#1d1d1d"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 16,
    "axes.titlesize": 22,
    "axes.titleweight": "bold",
    "axes.labelsize": 17,
    "axes.edgecolor": GRAY,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
})


def pct(value):
    """Round half up, so 62.25 shows as 62.3% (matching the paper)."""
    return f"{Decimal(str(value)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}%"


def read(name):
    with open(os.path.join(RESULTS, name), newline="") as f:
        return list(csv.DictReader(f))


def save(fig, name):
    fig.savefig(os.path.join(HERE, name), dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def graph_accuracy():
    v2 = read("results.csv")
    v1 = read("results_version1.csv")
    fig, ax = plt.subplots(figsize=(12, 7))
    for rows, color, label, offset in ((v1, ORANGE, "Version 1 (every game since 1999)", (40, -70)),
                                       (v2, BLUE, "Version 2 (last 6 seasons + roster)", (-30, 22))):
        x = [int(r["training_games"]) + 1 for r in rows]
        y = [float(r["accuracy_percent"]) for r in rows]
        ax.plot(x, y, color=color, linewidth=3, label=label)
        best = max(range(len(y)), key=y.__getitem__)
        ax.plot(x[best], y[best], "o", color=color, markersize=11, markeredgecolor="white", markeredgewidth=2)
        ax.annotate(f"Best: {pct(y[best])}\n({x[best] - 1:,} games)", (x[best], y[best]),
                    xytext=offset, textcoords="offset points", ha="center", va="bottom",
                    fontsize=14, color=color, fontweight="bold")
        ax.annotate(f"All data: {pct(y[-1])}", (x[-1], y[-1]), xytext=(8, -4),
                    textcoords="offset points", fontsize=14, color=color, va="center")
    for value, label in ((50, "Coin flip (50%)"), (66.5, "Betting favorites (66.5%)")):
        ax.axhline(value, color=GRAY, linestyle="--", linewidth=1.5)
        ax.text(12000, value + 0.4, label, color=GRAY, fontsize=13, ha="right")
    ax.set_xscale("log")
    ax.set_xticks([1, 11, 101, 1001, 5853])
    ax.set_xticklabels(["0", "10", "100", "1,000", "5,852"])
    ax.set_xlim(0.9, 13000)
    ax.set_ylim(42, 70)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="y", color="#e5e5e5")
    ax.set_xlabel("Number of past games each predictor learned from (log scale)")
    ax.set_ylabel("Games predicted correctly")
    ax.set_title("More data helps at first, then stops helping")
    ax.legend(loc="lower right", frameon=False, fontsize=14)
    fig.text(0.01, -0.02, "Tested on 1,420 games from the 2021-2025 seasons. "
             "Each value has a margin of error of about \u00b12.6 points.", fontsize=12, color=GRAY)
    save(fig, "graph1_accuracy.png")


def graph_which_data():
    row = read("ablation.csv")[-1]
    names = ["All stats", "No record", "No trend", "No trades", "No draft", "No roster", "Scores only"]
    labels = ["All five stats", "Without record", "Without trend", "Without trades",
              "Without draft", "Without roster", "Scores only (no stats)"]
    values = [float(row[n]) for n in names]
    fig, ax = plt.subplots(figsize=(12, 6.5))
    y = list(range(len(names)))[::-1]
    for yi, v, n in zip(y, values, names):
        color = ORANGE if n in ("No roster", "Scores only") else BLUE
        ax.plot([55, v], [yi, yi], color="#d0d0d0", linewidth=2, zorder=1)
        ax.plot(v, yi, "o", color=color, markersize=16, zorder=2)
        ax.text(v + 0.25, yi, pct(v), va="center", fontsize=15, fontweight="bold", color=color)
    ax.axvline(values[0], color=GRAY, linestyle=":", linewidth=1.5)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(55, 64)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_xlabel("Games predicted correctly by predictor 100 (all data)")
    ax.set_title("The roster stat mattered most")
    fig.text(0.01, -0.03, "Leaving out each stat in turn, tested on 1,420 games (2021-2025). "
             "Axis starts at 55%.", fontsize=12, color=GRAY)
    save(fig, "graph2_which_data.png")


def graph_live_season():
    rows = read("season_scoreboard.csv")
    scored = int(rows[0]["games_scored_v2"])
    games = {int(r["predictor"]): int(r["games_learned_from_now"]) for r in rows}
    bounds = [(1, 1), (2, 11), (12, 44), (45, 60), (61, 70), (71, 78), (79, 90), (91, 100)]
    groups = [(lo, hi, f"{games[lo]:,}-{games[hi]:,}") for lo, hi in bounds]
    groups[0] = (1, 1, "0\n(coin flips)")
    groups[-1] = (91, 100, f"{games[91]:,}-{games[100]:,}\n(most data)")
    shares = []
    for lo, hi, _ in groups:
        part = [int(r["right_v2"]) for r in rows if lo <= int(r["predictor"]) <= hi]
        shares.append(100 * sum(part) / len(part) / scored)
    fig, ax = plt.subplots(figsize=(12, 6.5))
    x = range(len(groups))
    colors = [GRAY] + [BLUE] * (len(groups) - 1)
    bars = ax.bar(x, shares, color=colors, width=0.65)
    for b, p in zip(bars, shares):
        ax.text(b.get_x() + b.get_width() / 2, p + 1.5, f"{p:.0f}%", ha="center", fontsize=15, fontweight="bold")
    ax.axhline(50, color=GRAY, linestyle="--", linewidth=1.5)
    ax.text(0, 51.5, "Coin flip (50%)", color=GRAY, fontsize=13, ha="center")
    ax.set_xticks(list(x))
    ax.set_xticklabels([g[2] for g in groups], fontsize=14)
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="y", color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.set_xlabel("Number of past games each predictor learned from")
    ax.set_ylabel("Live games predicted correctly")
    ax.set_title("Live test, 2026 season")
    fig.text(0.01, -0.08, f"Average for each group of predictors over {scored} live games (week 11 on), "
             "with picks saved before each game. Small differences between groups may be luck.",
             fontsize=12, color=GRAY)
    save(fig, "graph3_live_season.png")


if __name__ == "__main__":
    graph_accuracy()
    graph_which_data()
    graph_live_season()
    print("Wrote board/graph1_accuracy.png, board/graph2_which_data.png, board/graph3_live_season.png")
