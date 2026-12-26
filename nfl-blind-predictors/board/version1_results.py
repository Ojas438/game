"""Recompute the version 1 test results (every game since 1999, no roster stat).

Writes results/results_version1.csv, used by board/make_graphs.py.
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import data  # noqa: E402
from ablation import keep_only, run  # noqa: E402
from data import FEATURES, load_games  # noqa: E402

data.RECENT_SEASONS = 100  # version 1 learned from every game since 1999
games, _, _ = load_games()
counts, accuracy = run(games, [f for f in FEATURES if f != "roster"])
out = os.path.join(os.path.dirname(HERE), "results", "results_version1.csv")
with open(out, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["predictor", "training_games", "accuracy_percent"])
    for i, (n, a) in enumerate(zip(counts, accuracy)):
        writer.writerow([i + 1, n, f"{a:.2f}"])
best = max(accuracy)
print(f"best {best:.1f}% at {counts[accuracy.index(best)]} games, all data {accuracy[-1]:.1f}% ({counts[-1]} games)")
