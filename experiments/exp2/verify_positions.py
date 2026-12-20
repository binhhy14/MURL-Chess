"""Verify the 20 mate-in-three positions with an exhaustive forced-mate search.

For every position this script:
  1. finds every first move that forces checkmate within 5 plies
     (White, Black, White, Black, White#), and
  2. checks that there is no faster forced mate (within 1 or 3 plies).

A first move that forces mate is called a "key". A good puzzle has exactly
one key and no shorter mate.

At attacker nodes one winning continuation is enough.
At defender nodes every legal reply must still lose to a forced mate.

Run from the repository root:
    python experiments/exp2/verify_positions.py

Writes results/verified_keys.csv.
"""

import csv
import os
import sys
import time

import chess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)

from positions import POSITIONS  # noqa: E402


def attacker_mates(board, plies):
    """True if the side to move can force checkmate within `plies` plies."""
    if plies <= 0:
        return False

    for move in board.legal_moves:
        # On the last attacking ply only checking moves can give mate.
        if plies < 3 and not board.gives_check(move):
            continue

        board.push(move)
        if board.is_checkmate():
            board.pop()
            return True
        if plies >= 3 and not board.is_game_over() and defender_loses(board, plies - 1):
            board.pop()
            return True
        board.pop()

    return False


def defender_loses(board, plies):
    """True if every legal reply of the side to move allows a forced mate."""
    for move in board.legal_moves:
        board.push(move)
        lost = attacker_mates(board, plies - 1)
        board.pop()
        if not lost:
            return False
    return True


def keys(board, plies):
    """All first moves that force checkmate within `plies` plies."""
    found = []
    for move in list(board.legal_moves):
        board.push(move)
        if board.is_checkmate():
            mates = True
        elif board.is_game_over() or plies < 3:
            mates = False
        else:
            mates = defender_loses(board, plies - 1)
        board.pop()
        if mates:
            found.append(move)
    return found


def main():
    output_file = os.path.join(ROOT, "results", "verified_keys.csv")
    rows = []

    for number, (name, fen) in POSITIONS.items():
        board = chess.Board(fen)
        start = time.perf_counter()

        shorter = keys(board, 3)
        key_moves = keys(board, 5)
        seconds = time.perf_counter() - start

        san_keys = [board.san(m) for m in key_moves]
        status = "OK" if len(key_moves) == 1 and not shorter else "CHECK"

        print(
            f"{number:>2}. {name:<45} keys: {' '.join(m.uci() for m in key_moves) or '-':<12}"
            f" shorter mate: {'yes' if shorter else 'no':<3}  {status}  ({seconds:.1f} s)"
        )

        rows.append([
            number,
            name,
            " ".join(m.uci() for m in key_moves),
            " ".join(san_keys),
            len(key_moves),
            "Yes" if shorter else "No",
            status,
        ])

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Position",
            "Name",
            "Key (UCI)",
            "Key (SAN)",
            "Number of Keys",
            "Shorter Mate",
            "Status",
        ])
        writer.writerows(rows)

    print("Saved:", output_file)


if __name__ == "__main__":
    main()
