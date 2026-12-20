# Reinforcement Learning

## What is Reinforcement Learning?

Reinforcement learning (RL) is a method where an agent learns by interacting with an environment.

The basic idea is:

Agent
↓
Action
↓
Environment
↓
Reward
↓
Agent learns from the result

## Main Components

### Agent

The learner that chooses actions.

In chess, the agent can be a chess-playing program.

### Environment

The world in which the agent operates.

For this project, the environment is the chess game.

### State

The current situation.

For chess, the state includes the current board position and whose turn it is.

### Action

A choice made by the agent.

For chess, an action can be a legal chess move.

### Reward

A numerical value that tells the agent how good or bad the result was.

For example:
- Win → positive reward
- Loss → negative reward
- Draw → neutral reward

## Reinforcement Learning and Chess

A chess-playing agent can repeatedly:
1. Observe the board.
2. Choose a move.
3. Play the move.
4. Receive information about the result.
5. Learn from the result.

## Relationship to Neural Networks

A neural network can be used by the RL agent to help estimate which actions or positions are good.

So RL and neural networks are related, but they are not the same thing.

- Reinforcement learning = learning strategy
- Neural network = model that can represent what the agent learns

## How the Starter Program Uses RL

The professor-provided starter program (`src/Chess_AI_Python.py`) trains a
chess agent by **self-play**:

| RL part | In the starter program |
| --- | --- |
| State | The board as an 8 × 8 × 12 tensor, seen from the side to move |
| Action | A legal chess move |
| Reward | The game result (+1 win, −1 loss, 0 draw), applied to every move of the game once it ends |
| Policy | ε-greedy: a random legal move with probability ε, otherwise the move whose resulting position the network rates best |
| Learning | After each game, the network is updated toward a target: the reward minus γ times the opponent's next value (γ = 0.99), with mean squared error loss and the Adam optimizer |

ε starts at 1.0 (all random moves) and decays by a factor of 0.995 after each
update, down to 0.1, so the agent explores early and relies more on what it has
learned later.

## Where the Neural Network Is Used

The network (`ChessEvaluationNet`) estimates the value of a position. The agent
uses it in two places:

1. **Choosing moves:** it tries each legal move, evaluates the resulting
   position, and picks the best one.
2. **Learning:** it adjusts the network so its values move closer to the game
   results.

## Next Steps

- Train for more episodes and track how the win rate against a random player
  changes.
- Use the trained value network inside Minimax or MCTS and compare it with the
  material evaluation on the 20 mate-in-three positions.
