"""Combine the Minimax and MCTS results into one comparison table.

Reads:
    results/minimax_results.csv  (one row per position, written by run_minimax.py)
    results/mcts_results.csv     (one row per run, written by run_mcts.py)
    results/verified_keys.csv    (winning first moves, written by verify_positions.py)

Writes:
    results/comparison.csv       (one row per position)

MCTS is run several times per position, so its runs are summarized:
the most common move, the mean time, and how many runs proved a forced mate.

Run from anywhere:
    python experiments/exp2/compare_results.py
"""

import csv
import os
from collections import Counter, defaultdict
from statistics import mean

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
RESULTS = os.path.join(ROOT, "results")

minimax_file = os.path.join(RESULTS, "minimax_results.csv")
mcts_file = os.path.join(RESULTS, "mcts_results.csv")
keys_file = os.path.join(RESULTS, "verified_keys.csv")
output_file = os.path.join(RESULTS, "comparison.csv")


with open(minimax_file, newline="", encoding="utf-8") as file:
    minimax_rows = list(csv.DictReader(file))

with open(mcts_file, newline="", encoding="utf-8") as file:
    mcts_rows = list(csv.DictReader(file))


with open(keys_file, newline="", encoding="utf-8") as file:
    verified_keys = {int(r["Position"]): r["Key (UCI)"] for r in csv.DictReader(file)}


# Group the MCTS runs by position number.
mcts_by_position = defaultdict(list)
for row in mcts_rows:
    mcts_by_position[int(row["position"])].append(row)


with open(output_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow([
        "Position",
        "Name",
        "Pieces",
        "Legal Moves",
        "Verified Key",
        "Minimax Move",
        "Minimax Time (s)",
        "MCTS Move",
        "MCTS Runs",
        "MCTS Mean Time (s)",
        "MCTS Runs Proving Mate",
        "Minimax Matches Key",
        "MCTS Matches Key",
    ])

    minimax_hits = 0
    mcts_hits = 0

    for minimax_row in minimax_rows:
        position = int(minimax_row["Position"])
        runs = mcts_by_position.get(position, [])

        if not runs:
            print(f"Warning: no MCTS runs for position {position}")
            continue

        mcts_move = Counter(r["move"] for r in runs).most_common(1)[0][0]
        mcts_time = mean(float(r["time_seconds"]) for r in runs)
        proven = sum(r["proof_status"] == "PROVEN_MATE" for r in runs)
        key = verified_keys.get(position, "")
        minimax_hit = minimax_row["Best Move"] == key
        mcts_hit = mcts_move == key
        minimax_hits += minimax_hit
        mcts_hits += mcts_hit

        writer.writerow([
            position,
            minimax_row["Name"],
            minimax_row["Pieces"],
            minimax_row["Legal Moves"],
            key,
            minimax_row["Best Move"],
            f"{float(minimax_row['Average Time (s)']):.4f}",
            mcts_move,
            len(runs),
            f"{mcts_time:.4f}",
            proven,
            "Yes" if minimax_hit else "No",
            "Yes" if mcts_hit else "No",
        ])


print("Comparison results saved to:", output_file)
n = len(minimax_rows)
print(f"Minimax matched the verified key on {minimax_hits}/{n} positions")
print(f"MCTS matched the verified key on {mcts_hits}/{n} positions")
