# Neural Networks

## Why Neural Networks?

A neural network can learn patterns from data instead of relying only on manually written rules.

For chess, a neural network could learn to evaluate a chess position or predict a move.

## Basic Idea

Chess board
↓
Numerical representation
↓
Neural network
↓
Prediction

## Chess Board Representation

A chess board must be converted into numerical data before it can be given to a neural network.

One possible representation is an 8 × 8 × 12 tensor.

The 12 layers can represent:
- White pawn
- White knight
- White bishop
- White rook
- White queen
- White king
- Black pawn
- Black knight
- Black bishop
- Black rook
- Black queen
- Black king

## The Starter Program

The professor-provided starter program is `src/Chess_AI_Python.py`. It uses a
neural network as a **position evaluator**.

- **Input:** the 8 × 8 × 12 tensor above. When it is Black's turn, the colors
  are swapped and the board is rotated, so the network always sees the
  position from the side to move.
- **Network:** three convolutional layers (12 → 64 → 128 → 128 channels,
  3 × 3 kernels) that look for patterns between nearby squares, then two dense
  layers (8,192 → 256 → 1).
- **Output:** one number between −1 and 1 (tanh), the estimated value of the
  position for the side to move.
- **Training:** the network is trained by reinforcement learning through
  self-play (see `reinforcement_learning.md`).

## Connection to This Project

My MCTS uses random or tactical rollouts and a material count to judge
positions. A trained network could replace both, which is the main idea behind
AlphaZero: a policy network suggests moves and a value network judges
positions, guiding MCTS instead of rollouts.

## Next Steps

- Train the starter network on more games and measure whether its evaluation
  improves.
- Use the network's value in place of the material evaluation in
  `src/minimax.py` and in the MCTS rollouts, and test it on the 20 positions.
