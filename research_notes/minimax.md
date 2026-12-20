# Minimax

## What is Minimax?

Minimax is a search algorithm used for two-player games such as chess.

The algorithm assumes:

- White tries to maximize the evaluation score.
- Black tries to minimize the evaluation score.

## How It Works

1. Generate legal moves.
2. Make a move.
3. Recursively search the resulting position.
4. Evaluate the position when the search reaches the chosen depth.
5. Choose the best score for the current player.

## Depth

The project defines depth by full moves:

- Depth 1 = 1 White move + 1 Black move = 2 plies
- Depth 3 = 3 White moves + 3 Black moves = 6 plies

A mate in three takes at most 5 plies (White, Black, White, Black, White#),
so a 6-ply search is deep enough to see every mate-in-three line.

## Board Evaluation

My current evaluation function uses material:

- Pawn = 1
- Knight = 3
- Bishop = 3
- Rook = 5
- Queen = 9

Positive score = advantage for White.

Negative score = advantage for Black.

Checkmate is given a much larger score.

## Implementation

The main implementation is in:

`src/minimax.py`

## Experiment

Minimax was tested on the 20 mate-in-three positions in `positions.py`.

Final experiment:

- Depth 3 (6 plies)
- Alpha-beta pruning
- 5 runs per position

The experiment recorded the best move, the execution time, the number of legal
moves and the number of pieces.

## Results

- Minimax found the verified winning first move in **20 / 20** positions.
- Mean time: **14.1 s** per position (from 1.2 s on position 13 to 44.8 s on
  position 2).
- Full table: `reports/task2.md` and `results/comparison.csv`.

## Observations

### Why depth matters

An earlier version counted depth as single moves (3 plies) and had no
alpha-beta pruning. It could not see the final mating move of a mate in three,
so it often chose a move that only won material.

After switching to 6 plies, every mating line fits inside the search, and the
checkmate score (±10,000) outweighs any material gain. This is why Minimax
found all 20 keys.

### Execution time

Time depends more on the number of legal moves (the branching factor) than on
the number of pieces. Position 2 had 31 legal moves and took 44.8 s, while
position 18 had only 3 legal moves and took 2.7 s.

### Alpha-beta pruning

Alpha-beta pruning skips branches that cannot change the final decision. It
gives the same move as plain Minimax but searches far fewer positions, which
is what makes a 6-ply search practical in Python.
