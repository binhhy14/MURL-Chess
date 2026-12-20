import sys
import os
import csv
import time
import chess

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from minimax import find_best_move


# The 20 shared positions (see positions.py in the project root)
from positions import FENS as positions, NAMES as position_names


# Professor's depth 3 means:
# 3 White moves + 3 Black moves = 6 plies
depth = 3

# Number of times to run each position
runs = 5


# Save results here
output_file = os.path.join(
    os.path.dirname(__file__),
    "..",
    "..",
    "results",
    "minimax_results.csv"
)


# Make sure the results folder exists
os.makedirs(os.path.dirname(output_file), exist_ok=True)


# Store all experiment results
results = []


# Run every chess position
for position_number, board_position in positions.items():

    board = chess.Board(board_position)

    # Count legal moves in the original position
    number_of_legal_moves = len(list(board.legal_moves))

    # Count pieces in the original position
    number_of_pieces = len(board.piece_map())

    # Store total execution time
    total_time = 0

    # Store the result from the last run
    best_move = None
    best_score = None

    # Run the same position multiple times
    for run in range(runs):

        # Create a fresh board for every run
        board = chess.Board(board_position)

        # Start timing
        start_time = time.perf_counter()

        # Run Minimax
        best_move, best_score = find_best_move(
            board,
            depth
        )

        # Stop timing
        end_time = time.perf_counter()

        # Add this run's execution time
        total_time += end_time - start_time

    # Calculate average execution time
    average_time = total_time / runs

    # Store the result
    results.append([
        position_number,
        position_names[position_number],
        number_of_pieces,
        number_of_legal_moves,
        best_move,
        best_score,
        average_time
    ])

    # Print result to terminal
    print("\nPosition:", position_number)
    print("Name:", position_names[position_number])
    print("Number of pieces:", number_of_pieces)
    print("Legal moves:", number_of_legal_moves)
    print("Depth:", depth)
    print("Total plies:", depth * 2)
    print("Best move:", best_move)
    print("Best score:", best_score)
    print("Average execution time:", average_time, "seconds")


# Save all results to CSV
with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8"
) as csv_file:

    writer = csv.writer(csv_file)

    writer.writerow([
        "Position",
        "Name",
        "Pieces",
        "Legal Moves",
        "Best Move",
        "Best Score",
        "Average Time (s)"
    ])

    writer.writerows(results)


print("\nMinimax results saved to:", output_file)