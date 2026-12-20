# Experiment 1: Search Cost vs. Board Size

This experiment timed Minimax and MCTS on simple positions with 4, 6, 8, 10 and
12 pieces, to see how the size of a position affects search time.
Code: `experiments/exp1/`.

## Setup

**Minimax** (`experiments/exp1/minimax.py`)

- Depth 3
- 5 runs per position

**MCTS** (`experiments/exp1/mcts.py`)

- 1,000 iterations
- Maximum simulation length: 40 plies
- 5 runs per position

## Positions

| Pieces | FEN |
| --- | --- |
| 4 | `r5k1/8/8/8/8/8/8/6KR w - - 0 1` |
| 6 | `r5k1/3p4/8/8/8/3P4/8/6KR w - - 0 1` |
| 8 | `rn4k1/3p4/8/8/8/3P4/8/1N4KR w - - 0 1` |
| 10 | `rn4k1/8/2pp4/8/8/2PP4/8/1N4KR w - - 0 1` |
| 12 | `rn3bk1/8/2pp4/8/8/2PP4/8/1N3BKR w - - 0 1` |

## Results

| Pieces | Legal moves | Minimax time | MCTS time |
| --- | --- | --- | --- |
| 4 | 11 | 0.1015 s | 2.6254 s |
| 6 | 12 | 0.1301 s | 2.8991 s |
| 8 | 15 | 0.1635 s | 3.0152 s |
| 10 | 15 | 0.1561 s | 2.9517 s |
| 12 | 17 | 0.2192 s | 3.1340 s |

## Observations

- Execution time generally increased with the number of legal moves. Positions
  with fewer legal moves have smaller search trees and are faster to search.
- The number of pieces alone does not determine difficulty: the 8- and
  10-piece positions both had 15 legal moves and took about the same time.
- The Minimax and MCTS times are not a direct speed comparison, because the two
  methods use different search settings.
