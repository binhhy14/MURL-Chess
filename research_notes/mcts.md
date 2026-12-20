# Monte Carlo Tree Search

## What is MCTS?

Monte Carlo Tree Search (MCTS) is a search method that uses repeated
simulations to explore possible moves.

## Four Main Steps

1. Selection
2. Expansion
3. Simulation
4. Backpropagation

## Selection

The algorithm chooses a promising child node using UCB.

## Expansion

A new child node is created from an unexplored legal move.

## Simulation

The algorithm plays moves from the new node until the simulation reaches the
maximum depth or the game ends. My final version uses tactical rollouts that
prefer checks and captures instead of purely random moves.

## Backpropagation

The simulation result is passed back through the nodes that were visited.

Each node updates:

- visit count
- reward

## UCB

UCB balances:

- Exploitation: choose moves that performed well.
- Exploration: try moves that have been explored less.

My implementation uses UCT with exploration constant 1.414 (about √2).

## Implementation

The main implementation is in `src/mcts.py`. Besides the four steps above, it:

- tries to **prove** a forced mate inside the tree (`prove_mate`),
- extracts the mating line (`extract_mate_line`), and
- checks that line independently (`verify_mate_line`).

`test_p6.py` prints the search tree and the proof for position 6.

## Experiment

MCTS was tested on the same 20 positions as Minimax (`positions.py`).

Final experiment:

- Depth 3 (6 plies)
- Batches of 1,000 iterations, up to 10,000 iterations per run
- Stops early once a forced mate is proven
- 3 runs per position, with different random seeds

## Results

- MCTS found the verified winning first move in **14 / 20** positions.
- It proved a forced mate (`PROVEN_MATE`) in 13 positions.
- Mean time: **127.2 s** per position, compared with 14.1 s for Minimax.
- All 3 runs chose the same move on every position.
- Full table: `reports/task2.md` and `results/comparison.csv`.

## Observations

### MCTS vs. Minimax

On these puzzles Minimax was both faster and more accurate. A mate in three is
a short, exact problem: one quiet move can decide the game, and Minimax checks
every reply. MCTS estimates values from samples, so it can spend most of its
visits on a natural-looking move (such as a capture) and miss the key.

### Where MCTS failed

MCTS missed positions 5, 7, 11, 13, 14 and 15. In these puzzles the key is a
quiet move or a sacrifice, which random or tactical rollouts rarely play
correctly within the iteration budget.

### Earlier experiment

An earlier version used 1,000 iterations with random rollouts and 5 runs per
position. It was faster (about 0.24 s per position) but agreed with Minimax on
only 5 of the 20 positions. Increasing the budget to 10,000 iterations and
adding mate proof raised accuracy to 14 / 20, at a much higher time cost.

### Future work

Compare both methods at the same time budget, and replace rollouts with a
learned evaluation, as AlphaZero does.
