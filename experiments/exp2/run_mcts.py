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
# 20 CHESS POSITIONS
# ============================================================

positions = {
    1: "r1b1k1nr/p2p1ppp/n2B4/1p1NPN1P/6P1/3P1Q2/P1P1K3/q5b1 w - - 0 1",

    2: "1r4r1/pbpkpn1p/1b3P2/8/8/B1PB1q2/P4PPP/3R2K1 w - - 0 1",

    3: "1Q6/5pk1/2p3p1/1p2N2p/1b5P/1b4n1/r5P1/2K5 b - - 0 1",

    4: "rnb1kb1r/pp3ppp/2p5/4q3/4n3/3Q4/PPPB1PPP/2KR1BNR w - - 0 1",

    5: "8/6R1/7p/5K1k/8/6p1/5bPP/4N3 w - - 0 1",

    6: "7k/3Q2pp/4r3/8/8/8/3r3P/6K1 w - - 0 1",

    7: "6rk/6pp/8/8/8/3Q3N/8/4R2K w - - 0 1",

    8: "2N3rk/5Qpp/8/8/8/8/5R2/2K5 w - - 0 1",

    9: "1R4rk/3N2pp/7Q/8/8/6K1/8/8 w - - 0 1",

    10: "4R3/6pk/3Q4/5N2/2p5/8/7p/1K6 w - - 0 1",

    11: "1rN3k1/5pp1/8/4Q3/1q1R4/8/5PP1/6K1 w - - 0 1",

    12: "6N1/Q4Rpk/8/8/8/6n1/8/K7 w - - 0 1",

    13: "2n4k/3R4/3p4/8/4N3/8/8/3nK3 w - - 0 1",

    14: "6rk/6pp/7P/1N2Q3/6pb/8/8/6K1 w - - 0 1",

    15: "r2B2k1/5ppp/8/5Q2/8/R7/5PPP/6K1 w - - 0 1",

    16: "7k/1P6/6p1/8/8/6K1/5R2/8 w - - 0 1",

    17: "6k1/P2P4/5R2/6b1/8/8/6K1/8 w - - 0 1",

    18: "3Nk3/2P3b1/8/8/8/8/8/K5R1 w - - 0 1",

    19: "8/n5kP/3P4/8/2Q5/5K2/8/8 w - - 0 1",

    20: "7k/b1Pn4/R6P/8/8/6K1/8/8 w - - 0 1",
}


# ============================================================
# POSITION NAMES
# ============================================================

position_names = {
    1: "The Immortal Game",
    2: "The Evergreen Game",
    3: "The Game of the Century",
    4: "Réti's Mate",
    5: "Loyd's Charles XII Problem",
    6: "Back-Rank Mate: Queen Sacrifices",
    7: "Back-Rank Mate: Quiet Knight Move",
    8: "Queen Sacrifice and Knight Support",
    9: "Rook Sacrifice: Queen on the Long Diagonal",
    10: "Rook Sacrifice: Queen and Knight Mate",
    11: "Anastasia's Mate",
    12: "Arabian Mate",
    13: "Arabian Mate: Rook Lift",
    14: "Smothered Mate",
    15: "Double-Check Mate",
    16: "Promotion Mate",
    17: "Double Promotion",
    18: "Under-Promotion to a Rook",
    19: "Under-Promotion to a Bishop",
    20: "Under-Promotion to a Knight",
}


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