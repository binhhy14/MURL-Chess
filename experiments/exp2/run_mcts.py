import csv
import os
import sys
import time

import chess


# ============================================================
# ADD PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
    )
)

sys.path.insert(0, PROJECT_ROOT)

from src.mcts import run_mcts


# ============================================================
# EXPERIMENT SETTINGS
# ============================================================

# Professor's convention:
#
# depth = 3
#
# means:
#
# 3 White moves + 3 Black moves
# = 6 plies.
#
# A mate-in-3 can finish earlier.
#
# Maximum attacking line:
#
# White - Black - White - Black - White#
#
# = 5 plies.

DEPTH = 3

# MCTS iterations per batch.
ITERATIONS = 1000

# Maximum total MCTS iterations for one run.
MAX_ITERATIONS = 10000

# Independent runs for each position.
RUNS = 3

# Base random seed.
#
# Run 1 -> 43
# Run 2 -> 44
# Run 3 -> 45
SEED = 42


# ============================================================
# 20 CHESS POSITIONS (shared list in positions.py)
# ============================================================

from positions import FENS as positions, NAMES as position_names


# ============================================================
# VERIFY MATE LINE
# ============================================================

def verify_mate_line(
    fen: str,
    line,
) -> bool:
    """
    Independently verify the reported mate line.

    Requirements:

        1. At least 1 ply.
        2. At most 5 plies.
        3. Every move is legal.
        4. Final position is actual checkmate.

    We allow fewer than 5 plies because a position
    can be checkmated before the attacker's third move.
    """

    if line is None:
        return False

    if len(line) < 1 or len(line) > 5:
        return False

    board = chess.Board(fen)

    for move in line:

        if isinstance(move, str):

            try:
                chess_move = chess.Move.from_uci(move)

            except ValueError:
                return False

        elif isinstance(move, chess.Move):

            chess_move = move

        else:

            return False

        if chess_move not in board.legal_moves:
            return False

        board.push(chess_move)

    return board.is_checkmate()


# ============================================================
# FORMAT LINE
# ============================================================

def line_to_uci(line):
    """
    Convert a line to UCI strings.
    """

    if line is None:
        return None

    result = []

    for move in line:

        if isinstance(move, str):

            result.append(move)

        elif isinstance(move, chess.Move):

            result.append(move.uci())

        else:

            raise TypeError(
                "Mate line contains unsupported "
                f"move type: {type(move)}"
            )

    return result


# ============================================================
# RUN ONE POSITION
# ============================================================

def run_position(
    position_id: int,
    fen: str,
):

    print()
    print("=" * 75)
    print(
        f"Position {position_id}: "
        f"{position_names[position_id]}"
    )
    print("=" * 75)

    print(f"FEN: {fen}")

    results = []

    for run_number in range(
        1,
        RUNS + 1,
    ):

        print()
        print(
            f"Run {run_number}/{RUNS}"
        )

        board = chess.Board(fen)

        start_time = time.perf_counter()

        # ----------------------------------------------------
        # MCTS
        # ----------------------------------------------------

        result = run_mcts(
            board=board,
            depth=DEPTH,
            iterations=ITERATIONS,
            max_iterations=MAX_ITERATIONS,
            seed=SEED + run_number,
        )

        elapsed = (
            time.perf_counter()
            - start_time
        )

        # ----------------------------------------------------
        # Selected move
        # ----------------------------------------------------

        selected_move_uci = result["move"]

        # ----------------------------------------------------
        # Mate line
        # ----------------------------------------------------

        mate_line = result["line"]

        mate_line_uci = line_to_uci(
            mate_line
        )

        # ----------------------------------------------------
        # Independent verification
        # ----------------------------------------------------

        verified = verify_mate_line(
            fen,
            mate_line_uci,
        )

        # ----------------------------------------------------
        # Result information
        # ----------------------------------------------------

        proof_status = result["status"]

        forced_mate = result["forced_mate"]

        iterations_used = result["iterations"]

        # ----------------------------------------------------
        # Print
        # ----------------------------------------------------

        print(
            f"Selected move: "
            f"{selected_move_uci}"
        )

        print(
            f"Proof status: "
            f"{proof_status}"
        )

        print(
            f"Forced mate: "
            f"{forced_mate}"
        )

        print(
            f"Mate line: "
            f"{mate_line_uci}"
        )

        print(
            f"Verified forced mate: "
            f"{verified}"
        )

        print(
            f"Iterations: "
            f"{iterations_used}"
        )

        print(
            f"Time: "
            f"{elapsed:.4f} seconds"
        )

        # ----------------------------------------------------
        # Save result
        # ----------------------------------------------------

        results.append(
            {
                "run": run_number,

                "move": selected_move_uci,

                "proof_status": proof_status,

                "forced_mate": forced_mate,

                "mate_line": (
                    " ".join(mate_line_uci)
                    if mate_line_uci
                    else ""
                ),

                "verified_forced_mate": verified,

                "iterations": iterations_used,

                "time_seconds": elapsed,
            }
        )

    return results


# ============================================================
# MAIN EXPERIMENT
# ============================================================

def main():

    os.makedirs(
        "results",
        exist_ok=True,
    )

    csv_path = (
        "results/mcts_results.csv"
    )

    all_rows = []

    # --------------------------------------------------------
    # Run all 20 positions
    # --------------------------------------------------------

    for position_id, fen in positions.items():

        results = run_position(
            position_id,
            fen,
        )

        for result in results:

            all_rows.append(
                {
                    "position": position_id,

                    "name": position_names[
                        position_id
                    ],

                    "depth": DEPTH,

                    "run": result["run"],

                    "move": result["move"],

                    "proof_status": (
                        result["proof_status"]
                    ),

                    "forced_mate": (
                        result["forced_mate"]
                    ),

                    "mate_line": (
                        result["mate_line"]
                    ),

                    "verified_forced_mate": (
                        result[
                            "verified_forced_mate"
                        ]
                    ),

                    "iterations": (
                        result["iterations"]
                    ),

                    "time_seconds": (
                        result["time_seconds"]
                    ),
                }
            )

    # ========================================================
    # SAVE CSV
    # ========================================================

    fieldnames = [
        "position",
        "name",
        "depth",
        "run",
        "move",
        "proof_status",
        "forced_mate",
        "mate_line",
        "verified_forced_mate",
        "iterations",
        "time_seconds",
    ]

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        writer.writerows(
            all_rows
        )

    # ========================================================
    # FINAL MESSAGE
    # ========================================================

    print()
    print("=" * 75)
    print("EXPERIMENT COMPLETE")
    print("=" * 75)

    print(
        f"Results saved to: {csv_path}"
    )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()