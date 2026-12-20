# MURL Chess: Minimax vs. Monte Carlo Tree Search

Research code for the **Machine Learning, Chess and Mathematics** project at the
UIC MSCS Undergraduate Research Laboratory ([MURL](https://murl.uic.edu/)), Fall 2026.

This repository compares two game-tree search algorithms on 20 mate-in-three chess
positions:

- **Minimax with alpha-beta pruning** (`src/minimax.py`)
- **Monte Carlo tree search (MCTS)** with UCT selection and forced-mate proof (`src/mcts.py`)

It also contains notes on neural networks and reinforcement learning, and the
professor-provided PyTorch starter program (`src/Chess_AI_Python.py`) for future
work on a learned evaluation.

## Research poster

My results appear as the "Binh Tran: Separate Benchmark" on the team's MURL
poster, *Machine Learning, Chess and Mathematics* (Fall 2026), by Akbar Aman,
La Min Aung, Hari Dokku, Yohan Edapparambil, Nisarg Kansagra, Pratham Kembhavi,
David Mendoza, Revanth Pandeti, Krisha Patel and Binh Tran.

[![MURL research poster](poster/MURL_Chess_Poster_Fall2026.png)](poster/MURL_Chess_Poster_Fall2026.pdf)

[Open the full poster (PDF)](poster/MURL_Chess_Poster_Fall2026.pdf). The team's
shared code archive is [ak23bar/murl-chess](https://github.com/ak23bar/murl-chess).

## Key results

On the 20 mate-in-three positions, searching to depth 3 (6 plies):

| Method | Matched the verified first move | Mean time per position |
| --- | --- | --- |
| Alpha-beta Minimax, 6 plies (5 runs per position) | **20 / 20** | **14.1 s** |
| MCTS, 6 plies, up to 10,000 iterations (3 runs per position) | **14 / 20** | **127.2 s** |

- Minimax was faster on every position and found the winning first move every time.
- MCTS returned the same move in all 3 runs of each position, so its misses are
  consistent, not random. It missed positions 5, 7, 11, 13, 14 and 15.
- Every key was confirmed by an exhaustive forced-mate search
  ([`verify_positions.py`](experiments/exp2/verify_positions.py)): each position has
  exactly one winning first move and no faster mate.
- MCTS proved a forced mate (`PROVEN_MATE`) in 13 of the 20 positions.
- The two methods used different budgets (fixed depth vs. iteration cap), so the
  times describe these settings, not the algorithms in general.

The full per-position table is in [`results/comparison.csv`](results/comparison.csv)
and [`reports/task2.md`](reports/task2.md). The raw MCTS runs are in
[`results/mcts_results.csv`](results/mcts_results.csv).

> **Note on position 16.** The MCTS runs used an earlier version of this board with
> the rook on f2 instead of f1. On that board MCTS played Rf7 (f2f7), which is the
> winning idea, so it is counted as a match above. `comparison.csv` compares exact
> moves on the corrected board and therefore shows 13/20 for MCTS.

## Methods

### Positions

The 20 positions are mate-in-three puzzles from the MURL project materials,
including famous games (the Immortal Game, the Evergreen Game, the Game of the
Century) and classic patterns (back-rank, Anastasia's, Arabian and smothered
mates, promotions and under-promotions). Both algorithms read them from one shared
file, [`positions.py`](positions.py). Positions 9 and 16 match the corrected boards
in the team's MURL archive.

**Verified keys.** [`experiments/exp2/verify_positions.py`](experiments/exp2/verify_positions.py)
searches every line exhaustively: at White's moves one winning continuation is
enough, and at Black's moves every legal reply must still lose. It confirms one
key per position and no mate in one or two
([`results/verified_keys.csv`](results/verified_keys.csv)).

**Depth convention.** Following the project's convention, *depth 3* means
3 White moves + 3 Black moves = **6 plies**. A mate in three needs at most
5 plies (White, Black, White, Black, White#).

### Minimax (`src/minimax.py`)

- Searches the full game tree to 6 plies with alpha-beta pruning.
- Evaluation: checkmate = ±10,000; otherwise material balance
  (pawn 1, knight 3, bishop 3, rook 5, queen 9).
- Each position is run 5 times; the reported time is the average.

### MCTS (`src/mcts.py`)

- UCT selection (exploration constant 1.414), expansion, tactical rollouts and
  backpropagation.
- Runs in batches of 1,000 iterations, up to 10,000 iterations per run, and
  stops early once a forced mate is proven within the 6-ply horizon.
- Each found line is checked by `verify_mate_line`.
- Each position is run 3 times with different random seeds.

### Experiment 1: search cost vs. board size

An earlier experiment ([`reports/task1.md`](reports/task1.md), code in
`experiments/exp1/`) timed both methods on simple boards with 4 to 12 pieces.
Time grew with the number of legal moves more than with the number of pieces.

## How to run

```bash
pip install -r requirements.txt

# Experiment 2: the 20 mate-in-three positions
python experiments/exp2/verify_positions.py   # writes results/verified_keys.csv (a few seconds)
python experiments/exp2/run_minimax.py   # writes results/minimax_results.csv
python experiments/exp2/run_mcts.py      # writes results/mcts_results.csv (slow: about 2 hours)
python experiments/exp2/compare_results.py   # writes results/comparison.csv
```

`torch` is only needed for `src/Chess_AI_Python.py`. The search experiments need
only `chess` and `numpy`.

## Repository structure

```text
murl-chess/
├── positions.py              # The 20 shared mate-in-three positions
├── poster/                   # MURL research poster (PDF and preview image)
├── src/
│   ├── minimax.py            # Minimax with alpha-beta pruning
│   ├── mcts.py               # MCTS with mate proof and line verification
│   └── Chess_AI_Python.py    # Professor-provided PyTorch starter (self-play RL)
├── experiments/
│   ├── exp1/                 # Experiment 1: 4- to 12-piece boards
│   └── exp2/                 # Experiment 2: 20 mate-in-three positions
│       ├── verify_positions.py   # Exhaustive check of each winning first move
│       ├── run_minimax.py
│       ├── run_mcts.py
│       └── compare_results.py
├── results/                  # CSV output from the experiments
├── reports/
│   ├── task1.md              # Experiment 1 results
│   └── task2.md              # Experiment 2 results (20 positions)
├── research_notes/           # Notes on Minimax, MCTS, neural networks, RL
├── sources/references.md
├── test_p6.py                # Prints the MCTS proof tree for position 6
└── requirements.txt
```

## Notes on the data

- `results/minimax_results.csv` holds the 6-ply Minimax results reported in
  `reports/task2.md` (average of 5 runs per position). Moves and scores were
  re-checked by rerunning `src/minimax.py`, and all 20 moves match.
- The MCTS results were produced before the positions were moved into
  `positions.py`; for positions 9 and 16 they used earlier versions of the boards
  (White king on g3, rook on f2). Both boards have the same winning first move.

## Future work

- Compare the methods at matched time budgets.
- Replace random/material rollouts with a learned evaluation, in the spirit of
  AlphaZero's policy and value networks.

## Acknowledgments

Chess positions, the reinforcement learning materials and the starter program
`src/Chess_AI_Python.py` were provided by Prof. Evangelos Kobotis and
Prof. Drew Shulman as part of MURL.
See [`sources/references.md`](sources/references.md) for references.
