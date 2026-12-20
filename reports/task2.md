# Experiment 2: Minimax vs. MCTS on 20 Mate-in-Three Positions

### Table 1. Minimax and MCTS Results for the 20 Chess Positions

The table below compares the Minimax and MCTS results for the 20 chess positions.

Minimax was tested at depth 3, corresponding to 6 plies (3 White moves and
3 Black moves). 

MCTS was also tested at depth 3 (6 plies) with up to
10,000 iterations. Each position was run three times with MCTS, and the
average execution time was calculated across the three runs.


```text
Position   Pieces   Legal Moves   Minimax Move   Minimax Time (s)   MCTS Move   MCTS Time (s)
------------------------------------------------------------------------------------------------
   1         25         40           f5g7           29.5918           f5g7        238.7205
   2         21         31           d3f5           44.8206           d3f5        227.2302
   3         15         40           g3e2           18.5011           g3e2        133.1751
   4         27         43           d3d8           11.3690           d3d8        489.8542
   5          9         23           g7g3           28.2388           g7g5         94.1654
   6          8         22           d7c8            1.5659           d7c8         20.4780
   7          8         44           h3g5            8.0227           d3h7        191.6643
   8          8         41           f7g8            6.5189           f7g8         22.9551
   9          8         42           b8g8            6.4177           b8g8         46.0262
  10          8         51           e8h8            9.5467           e8h8         47.4367
  11         11         46           d4d8           37.2952           e5g7        246.0696
  12          7         35           f7g7            5.3130           f7g7         30.4633
  13          7         21           e4f6            1.1880           d7d8         72.8469
  14         10         35           b5d6           22.4631           e5g7        173.3644
  15         12         51           a3a8           24.9783           f5h7        197.6158
  16          5         26           f1f7            1.5139           f2f7         40.0534
  17          6         30           d7d8q           5.0609           d7d8q       123.0871
  18          6          3           g1g7            2.6577           g1g7          8.6877
  19          6         38           c4g8            3.4352           c4g8         56.9775
  20          7         24           c7c8q          13.7978           c7c8q        82.8459
```

Notes:

- Every Minimax move above is the verified key (20/20). MCTS matched the key on
  14/20 positions and missed positions 5, 7, 11, 13, 14 and 15.
- Mean time per position: Minimax 14.1 s, MCTS 127.2 s.
- The MCTS run of position 16 used an earlier board with the rook on f2, so its
  move is written f2f7; it is the same key, Rf7.
- Keys were checked with `experiments/exp2/verify_positions.py`
  (`results/verified_keys.csv`).
