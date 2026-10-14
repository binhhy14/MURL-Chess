from __future__ import annotations

from dataclasses import dataclass, field
import math
import random
from typing import Optional

import chess


# ============================================================
# CONSTANTS
# ============================================================

MATE_VALUE = 1.0

PROVEN_MATE = "PROVEN_MATE"
REFUTED = "REFUTED"
NOT_PROVEN = "NOT_PROVEN"

MATERIAL_VALUES = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 0,
}


# ============================================================
# BOARD EVALUATION
# ============================================================

def material_score(board: chess.Board) -> float:
    """
    Material score from White's perspective.

    Positive = White has more material.
    Negative = Black has more material.
    """

    score = 0

    for piece_type, value in MATERIAL_VALUES.items():
        score += (
            len(board.pieces(piece_type, chess.WHITE))
            * value
        )

        score -= (
            len(board.pieces(piece_type, chess.BLACK))
            * value
        )

    return float(score)


def terminal_value(
    board: chess.Board,
    attacker: chess.Color,
) -> Optional[float]:
    """
    Return terminal result from attacker's perspective.

    +1 = attacker checkmates
    -1 = attacker gets checkmated
     0 = draw
    None = game continues
    """

    if board.is_checkmate():

        # The side NOT to move delivered checkmate.
        if board.turn != attacker:
            return MATE_VALUE

        return -MATE_VALUE

    if board.is_stalemate():
        return 0.0

    if board.is_insufficient_material():
        return 0.0

    if board.is_fivefold_repetition():
        return 0.0

    if board.is_seventyfive_moves():
        return 0.0

    return None


# ============================================================
# TACTICAL HELPERS
# ============================================================

def gives_check(
    board: chess.Board,
    move: chess.Move,
) -> bool:
    """
    Check whether a move gives check.
    """

    board.push(move)
    result = board.is_check()
    board.pop()

    return result


def gives_checkmate(
    board: chess.Board,
    move: chess.Move,
    attacker: chess.Color,
) -> bool:
    """
    Check whether a move immediately checkmates
    the opponent.
    """

    board.push(move)

    result = (
        board.is_checkmate()
        and board.turn != attacker
    )

    board.pop()

    return result


def immediate_mate_moves(
    board: chess.Board,
    attacker: chess.Color,
) -> list[chess.Move]:
    """
    Return all moves that immediately checkmate
    the opponent.
    """

    mates = []

    for move in board.legal_moves:

        board.push(move)

        is_mate = (
            board.is_checkmate()
            and board.turn != attacker
        )

        board.pop()

        if is_mate:
            mates.append(move)

    return mates


# ============================================================
# MOVE ORDERING
# ============================================================

def move_priority(
    board: chess.Board,
    move: chess.Move,
) -> float:
    """
    Tactical move ordering.

    This does NOT decide the final move.

    It only determines which legal moves MCTS
    explores first.
    """

    score = 0.0

    # --------------------------------------------------------
    # Captures
    # --------------------------------------------------------

    if board.is_capture(move):

        score += 5.0

        captured_piece = board.piece_at(
            move.to_square
        )

        if captured_piece is not None:

            score += MATERIAL_VALUES.get(
                captured_piece.piece_type,
                0,
            )

    # --------------------------------------------------------
    # Promotions
    # --------------------------------------------------------

    if move.promotion is not None:

        score += 8.0

        if move.promotion == chess.QUEEN:
            score += 3.0

    # --------------------------------------------------------
    # Check / checkmate
    # --------------------------------------------------------

    board.push(move)

    if board.is_check():
        score += 10.0

    if board.is_checkmate():
        score += 1000.0

    board.pop()

    return score


def ordered_moves(
    board: chess.Board,
) -> list[chess.Move]:
    """
    Return legal moves from most tactical
    to least tactical.
    """

    moves = list(board.legal_moves)

    moves.sort(
        key=lambda move: move_priority(
            board,
            move,
        ),
        reverse=True,
    )

    return moves


# ============================================================
# ROLLOUT MOVE SELECTION
# ============================================================

def choose_rollout_move(
    board: chess.Board,
    attacker: chess.Color,
) -> chess.Move:
    """
    Choose a move during simulation.

    This is still a rollout, NOT Minimax.

    Attacker:
        prefers checks, captures, promotions,
        and especially immediate mate.

    Defender:
        prefers captures, checks, and moves that
        remove immediate mating threats.
    """

    legal_moves = list(board.legal_moves)

    if not legal_moves:
        raise ValueError(
            "No legal moves available."
        )

    current_side = board.turn
    is_attacker_turn = (
        current_side == attacker
    )

    # --------------------------------------------------------
    # Immediate mate always has highest priority.
    # --------------------------------------------------------

    mates = immediate_mate_moves(
        board,
        attacker,
    )

    if mates:
        return random.choice(mates)

    scored_moves = []

    # --------------------------------------------------------
    # Score every legal move.
    # --------------------------------------------------------

    for move in legal_moves:

        score = 0.0

        # ----------------------------------------------------
        # Captures
        # ----------------------------------------------------

        if board.is_capture(move):

            score += 8.0

            captured_piece = board.piece_at(
                move.to_square
            )

            if captured_piece is not None:

                score += MATERIAL_VALUES.get(
                    captured_piece.piece_type,
                    0,
                )

        # ----------------------------------------------------
        # Promotions
        # ----------------------------------------------------

        if move.promotion is not None:

            score += 10.0

            if move.promotion == chess.QUEEN:
                score += 3.0

        # ----------------------------------------------------
        # Make move and inspect resulting position.
        # ----------------------------------------------------

        board.push(move)

        gives_check_now = board.is_check()

        opponent_has_mate = bool(
            immediate_mate_moves(
                board,
                attacker,
            )
        )

        board.pop()

        # ----------------------------------------------------
        # Checks are tactically important.
        # ----------------------------------------------------

        if gives_check_now:
            score += 8.0

        # ----------------------------------------------------
        # DEFENDER LOGIC
        #
        # If the defender makes a move that allows the
        # attacker to mate immediately, strongly penalize it.
        # ----------------------------------------------------

        if not is_attacker_turn:

            if opponent_has_mate:
                score -= 100.0

            else:
                # Defensive moves that remove immediate
                # mating threats get a small bonus.
                score += 2.0

        # ----------------------------------------------------
        # ATTACKER LOGIC
        # ----------------------------------------------------

        else:

            if not opponent_has_mate:
                score += 1.0

        scored_moves.append(
            (move, score)
        )

    # --------------------------------------------------------
    # Sort strongest tactical moves first.
    # --------------------------------------------------------

    scored_moves.sort(
        key=lambda item: item[1],
        reverse=True,
    )

    top_count = min(
        5,
        len(scored_moves),
    )

    top_moves = scored_moves[:top_count]

    # --------------------------------------------------------
    # Attacker:
    # mostly choose tactical moves.
    # --------------------------------------------------------

    if is_attacker_turn:

        if random.random() < 0.90:
            return random.choice(
                top_moves
            )[0]

        return random.choice(
            scored_moves
        )[0]

    # --------------------------------------------------------
    # Defender:
    # mostly choose strong defensive moves.
    # --------------------------------------------------------

    if random.random() < 0.95:
        return random.choice(
            top_moves
        )[0]

    return random.choice(
        scored_moves
    )[0]


# ============================================================
# NODE
# ============================================================

@dataclass
class Node:

    board: chess.Board

    parent: Optional["Node"] = None

    move: Optional[chess.Move] = None

    children: list["Node"] = field(
        default_factory=list
    )

    visits: int = 0

    value: float = 0.0

    unexpanded_moves: list[chess.Move] = field(
        default_factory=list
    )

    proof: Optional[str] = None

    def __post_init__(self):

        if not self.unexpanded_moves:

            self.unexpanded_moves = ordered_moves(
                self.board
            )

    @property
    def mean_value(self) -> float:

        if self.visits == 0:
            return 0.0

        return (
            self.value
            / self.visits
        )


# ============================================================
# UCT
# ============================================================

def _uct_value(
    child: Node,
    parent: Node,
    exploration: float = 1.414,
) -> float:

    if child.visits == 0:
        return float("inf")

    exploitation = child.mean_value

    exploration_term = (
        exploration
        * math.sqrt(
            math.log(
                max(
                    parent.visits,
                    1,
                )
            )
            / child.visits
        )
    )

    return (
        exploitation
        + exploration_term
    )


# ============================================================
# STANDARD MCTS SELECTION
# ============================================================

def select_child(
    node: Node,
    attacker: chess.Color,
) -> Node:
    """
    Standard adversarial UCT selection.

    Attacker:
        maximize value.

    Defender:
        minimize value.
    """

    if not node.children:
        raise ValueError(
            "Cannot select child from leaf."
        )

    scores = []

    for child in node.children:

        score = _uct_value(
            child,
            node,
        )

        if node.board.turn != attacker:
            score = -score

        scores.append(
            (child, score)
        )

    return max(
        scores,
        key=lambda item: item[1],
    )[0]


# ============================================================
# PROOF-AWARE SELECTION
# ============================================================

def select_proof_child(
    node: Node,
    attacker: chess.Color,
) -> Optional[Node]:
    """
    Select a child for forced-mate proof search.

    Attacker node = OR:
        one child proving mate is enough.

    Defender node = AND:
        every legal defense must be beaten.

    Proven mate children are preferred.

    Refuted children are ignored whenever
    viable alternatives remain.
    """

    # ========================================================
    # DEFENDER NODE
    # ========================================================

    if node.board.turn != attacker:

        # If defenses remain unexplored, expansion
        # must discover another defense.
        if node.unexpanded_moves:
            return None

        if not node.children:
            return None

        viable_children = [
            child
            for child in node.children
            if child.proof != REFUTED
        ]

        if viable_children:

            return min(
                viable_children,
                key=lambda child: child.visits,
            )

        return min(
            node.children,
            key=lambda child: child.visits,
        )

    # ========================================================
    # ATTACKER NODE
    # ========================================================

    proven_children = [
        child
        for child in node.children
        if child.proof == PROVEN_MATE
    ]

    if proven_children:

        return max(
            proven_children,
            key=lambda child: child.visits,
        )

    viable_children = [
        child
        for child in node.children
        if child.proof != REFUTED
    ]

    if viable_children:

        return min(
            viable_children,
            key=lambda child: child.visits,
        )

    if node.children:

        return min(
            node.children,
            key=lambda child: child.visits,
        )

    return None


# ============================================================
# EXPANSION
# ============================================================

def expand(
    node: Node,
) -> Optional[Node]:
    """
    Expand exactly one previously unexplored move.
    """

    if not node.unexpanded_moves:
        return None

    move = node.unexpanded_moves.pop(0)

    new_board = node.board.copy()

    new_board.push(move)

    child = Node(
        board=new_board,
        parent=node,
        move=move,
    )

    node.children.append(child)

    return child


# ============================================================
# SIMULATION
# ============================================================

def simulation(
    board: chess.Board,
    attacker: chess.Color,
    remaining_plies: int,
) -> float:
    """
    Tactical MCTS rollout.

    This is NOT Minimax.

    It simply plays moves until:

        - checkmate
        - draw
        - search horizon
    """

    current_board = board.copy()

    for _ in range(
        max(
            0,
            remaining_plies,
        )
    ):

        terminal = terminal_value(
            current_board,
            attacker,
        )

        if terminal is not None:
            return terminal

        if not any(
            current_board.legal_moves
        ):
            break

        move = choose_rollout_move(
            current_board,
            attacker,
        )

        current_board.push(move)

    # --------------------------------------------------------
    # Check terminal position again.
    # --------------------------------------------------------

    terminal = terminal_value(
        current_board,
        attacker,
    )

    if terminal is not None:
        return terminal

    # --------------------------------------------------------
    # Soft material evaluation.
    #
    # IMPORTANT:
    # This is NEVER used to prove mate.
    # It only affects MCTS statistics.
    # --------------------------------------------------------

    material = material_score(
        current_board
    )

    if attacker == chess.WHITE:

        normalized = (
            material / 20.0
        )

    else:

        normalized = (
            -material / 20.0
        )

    return max(
        -0.25,
        min(
            0.25,
            normalized,
        ),
    )


# ============================================================
# BACKPROPAGATION
# ============================================================

def backpropagate(
    node: Node,
    result: float,
) -> None:
    """
    Backpropagate simulation result.
    """

    current = node

    while current is not None:

        current.visits += 1

        current.value += result

        current = current.parent


# ============================================================
# ONE MCTS ITERATION
# ============================================================

def run_iteration(
    root: Node,
    attacker: chess.Color,
    max_search_plies: int,
) -> None:
    """
    One complete MCTS iteration:

        Selection
        Expansion
        Simulation
        Backpropagation

    Proof-aware traversal is used so defender
    nodes systematically discover defenses.
    """

    node = root
    depth = 0

    # ========================================================
    # SELECTION
    # ========================================================

    while depth < max_search_plies:

        if node.board.is_game_over():
            break

        # ----------------------------------------------------
        # Defender nodes are AND nodes.
        #
        # If a defense has not been expanded yet,
        # stop and expand it.
        # ----------------------------------------------------

        if (
            node.board.turn != attacker
            and node.unexpanded_moves
        ):
            break

        # ----------------------------------------------------
        # Any remaining unexplored move.
        # ----------------------------------------------------

        if node.unexpanded_moves:
            break

        if not node.children:
            break

        # ----------------------------------------------------
        # Prefer proof-aware traversal.
        # ----------------------------------------------------

        proof_child = select_proof_child(
            node,
            attacker,
        )

        if proof_child is not None:

            node = proof_child

        else:

            node = select_child(
                node,
                attacker,
            )

        depth += 1

    # ========================================================
    # EXPANSION
    # ========================================================

    if depth < max_search_plies:

        child = expand(node)

        if child is not None:

            node = child

            depth += 1

    # ========================================================
    # SIMULATION
    # ========================================================

    remaining_plies = (
        max_search_plies
        - depth
    )

    result = simulation(
        node.board,
        attacker,
        remaining_plies,
    )

    # ========================================================
    # BACKPROPAGATION
    # ========================================================

    backpropagate(
        node,
        result,
    )


# ============================================================
# FORCED-MATE PROOF
# ============================================================

def prove_mate(
    node: Node,
    attacker: chess.Color,
    remaining_plies: int,
) -> Optional[bool]:
    """
    Determine whether the CURRENT MCTS tree proves
    a forced checkmate.

    Returns:

        True
            Forced mate proven.

        False
            Forced mate refuted.

        None
            Not enough tree information yet.

    This is proof bookkeeping over the MCTS tree.

    It does NOT use material evaluation.

    It does NOT use Minimax.
    """

    # ========================================================
    # CHECKMATE
    # ========================================================

    if node.board.is_checkmate():

        if node.board.turn != attacker:

            node.proof = PROVEN_MATE

            return True

        node.proof = REFUTED

        return False

    # ========================================================
    # HORIZON
    # ========================================================

    if remaining_plies <= 0:

        node.proof = REFUTED

        return False

    # ========================================================
    # OTHER TERMINAL POSITION
    # ========================================================

    if node.board.is_game_over():

        node.proof = REFUTED

        return False

    legal_moves = list(
        node.board.legal_moves
    )

    if not legal_moves:

        node.proof = REFUTED

        return False

    # ========================================================
    # DEFENDER = AND NODE
    #
    # EVERY legal defense must be beaten.
    # ========================================================

    if node.board.turn != attacker:

        # Not every defense has been explored yet.
        if len(node.children) < len(legal_moves):

            node.proof = None

            return None

        unknown = False

        for child in node.children:

            result = prove_mate(
                child,
                attacker,
                remaining_plies - 1,
            )

            # One surviving defense refutes
            # the forced mate.
            if result is False:

                node.proof = REFUTED

                return False

            if result is None:

                unknown = True

        if unknown:

            node.proof = None

            return None

        # Every defense was beaten.
        node.proof = PROVEN_MATE

        return True

    # ========================================================
    # ATTACKER = OR NODE
    #
    # ONE winning move is enough.
    # ========================================================

    unknown = False

    for child in node.children:

        result = prove_mate(
            child,
            attacker,
            remaining_plies - 1,
        )

        if result is True:

            node.proof = PROVEN_MATE

            return True

        if result is None:

            unknown = True

    # There are still attacker moves that have not
    # been explored.
    if len(node.children) < len(legal_moves):

        node.proof = None

        return None

    if unknown:

        node.proof = None

        return None

    # Every explored attacker move failed.
    node.proof = REFUTED

    return False


# ============================================================
# EXTRACT PROVEN MATE LINE
# ============================================================

def extract_mate_line(
    node: Node,
    attacker: chess.Color,
    remaining_plies: int,
) -> Optional[list[str]]:
    """
    Extract one legal line from a proven mate tree.

    The returned line must end in actual checkmate.
    """

    # --------------------------------------------------------
    # Checkmate
    # --------------------------------------------------------

    if node.board.is_checkmate():

        if node.board.turn != attacker:
            return []

        return None

    if remaining_plies <= 0:
        return None

    if node.proof != PROVEN_MATE:
        return None

    # ========================================================
    # ATTACKER = choose ONE winning continuation
    # ========================================================

    if node.board.turn == attacker:

        candidates = []

        for child in node.children:

            if child.proof != PROVEN_MATE:
                continue

            line = extract_mate_line(
                child,
                attacker,
                remaining_plies - 1,
            )

            if line is not None:

                candidates.append(
                    (
                        len(line),
                        child,
                        line,
                    )
                )

        if not candidates:
            return None

        # Shortest proven mate.
        _, best_child, best_line = min(
            candidates,
            key=lambda item: item[0],
        )

        return [
            best_child.move.uci()
        ] + best_line

    # ========================================================
    # DEFENDER = every child must be proven
    #
    # For displaying ONE line, choose the most visited
    # defense among the proven defenses.
    # ========================================================

    candidates = []

    for child in node.children:

        if child.proof != PROVEN_MATE:
            return None

        line = extract_mate_line(
            child,
            attacker,
            remaining_plies - 1,
        )

        if line is None:
            return None

        candidates.append(
            (
                child.visits,
                child,
                line,
            )
        )

    if not candidates:
        return None

    _, best_child, best_line = max(
        candidates,
        key=lambda item: item[0],
    )

    return [
        best_child.move.uci()
    ] + best_line


# ============================================================
# VERIFY MATE LINE
# ============================================================

def verify_mate_line(
    board: chess.Board,
    line: list[str],
) -> bool:
    """
    Verify that:

        1. every move is legal
        2. the line is no longer than 5 plies
        3. the final position is actual checkmate

    A mate-in-3 can finish early.

    Maximum possible mate-in-3 line:

        Attacker
        Defender
        Attacker
        Defender
        Attacker#

        = 5 plies
    """

    if not line:
        return False

    if len(line) > 5:
        return False

    test_board = board.copy()

    try:

        for uci in line:

            move = chess.Move.from_uci(
                uci
            )

            if move not in test_board.legal_moves:
                return False

            test_board.push(move)

    except (
        ValueError,
        chess.IllegalMoveError,
    ):
        return False

    return test_board.is_checkmate()


# ============================================================
# FIND PROVEN ROOT MOVE
# ============================================================

def find_proven_root_move(
    root: Node,
    attacker: chess.Color,
    total_search_plies: int,
) -> Optional[Node]:
    """
    Find a root move whose subtree actually proves
    a forced checkmate.
    """

    proven_children = []

    for child in root.children:

        result = prove_mate(
            child,
            attacker,
            total_search_plies - 1,
        )

        if result is True:

            proven_children.append(
                child
            )

    if not proven_children:
        return None

    # Among proven moves, prefer the one with
    # the greatest MCTS visit count.
    return max(
        proven_children,
        key=lambda child: child.visits,
    )


# ============================================================
# MAIN MCTS
# ============================================================

def run_mcts(
    board: chess.Board,
    depth: int = 3,
    iterations: int = 1000,
    max_iterations: int = 10000,
    seed: Optional[int] = None,
) -> dict:
    """
    Run pure MCTS.

    PROJECT CONVENTION:

        depth = 3

    means:

        3 White moves
        +
        3 Black moves

        = 6 plies

    A checkmate-in-3 itself can finish on ply 5,
    because the attacking side delivers mate on
    its third move.

    No Minimax is used.
    """

    # ========================================================
    # RANDOM SEED
    # ========================================================

    if seed is not None:
        random.seed(seed)

    # ========================================================
    # ALREADY TERMINAL
    # ========================================================

    if board.is_game_over():

        return {
            "move": None,
            "line": [],
            "forced_mate": False,
            "status": NOT_PROVEN,
            "iterations": 0,
            "visits": 0,
        }

    # The side to move is the attacker.
    attacker = board.turn

    # ========================================================
    # DEPTH CONVERSION
    #
    # depth 3 = 6 plies
    # ========================================================

    total_search_plies = (
        depth * 2
    )

    root = Node(
        board=board.copy()
    )

    total_iterations = 0

    # ========================================================
    # MCTS SEARCH
    # ========================================================

    while (
        total_iterations
        < max_iterations
    ):

        batch_size = min(
            iterations,
            max_iterations
            - total_iterations,
        )

        for _ in range(batch_size):

            run_iteration(
                root,
                attacker,
                total_search_plies,
            )

            total_iterations += 1

        # ----------------------------------------------------
        # Check whether the CURRENT TREE already proves
        # forced mate.
        # ----------------------------------------------------

        root_proof = prove_mate(
            root,
            attacker,
            total_search_plies,
        )

        if root_proof is True:
            break

    # ========================================================
    # NO CHILDREN
    # ========================================================

    if not root.children:

        return {
            "move": None,
            "line": [],
            "forced_mate": False,
            "status": NOT_PROVEN,
            "iterations": total_iterations,
            "visits": root.visits,
        }

    # ========================================================
    # ROOT MOVE
    # ========================================================

    proven_child = find_proven_root_move(
        root,
        attacker,
        total_search_plies,
    )

    # --------------------------------------------------------
    # CASE 1:
    # We actually proved a forced mate.
    # --------------------------------------------------------

    if proven_child is not None:

        best_child = proven_child

    # --------------------------------------------------------
    # CASE 2:
    # No forced mate proven yet.
    #
    # Choose the best NON-REFUTED candidate.
    # --------------------------------------------------------

    else:

        viable_children = []

        for child in root.children:

            result = prove_mate(
                child,
                attacker,
                total_search_plies - 1,
            )

            if result is not False:

                viable_children.append(
                    child
                )

        if viable_children:

            best_child = max(
                viable_children,
                key=lambda child: child.visits,
            )

        else:

            # Every currently explored move has been
            # refuted.
            best_child = max(
                root.children,
                key=lambda child: child.visits,
            )

    # ========================================================
    # CHECK WHETHER SELECTED ROOT MOVE IS PROVEN
    # ========================================================

    candidate_proof = prove_mate(
        best_child,
        attacker,
        total_search_plies - 1,
    )

    line = []

    forced_mate = False

    # ========================================================
    # PROVEN MATE
    # ========================================================

    if candidate_proof is True:

        continuation = extract_mate_line(
            best_child,
            attacker,
            total_search_plies - 1,
        )

        if continuation is not None:

            # Add root move.
            complete_line = [
                best_child.move.uci()
            ] + continuation

            # ------------------------------------------------
            # Final independent legality/checkmate check.
            # ------------------------------------------------

            if verify_mate_line(
                board,
                complete_line,
            ):

                line = complete_line

                forced_mate = True

    # ========================================================
    # FINAL STATUS
    # ========================================================

    if forced_mate:

        status = PROVEN_MATE

    elif candidate_proof is False:

        status = REFUTED

    else:

        status = NOT_PROVEN

    # ========================================================
    # RETURN
    # ========================================================

    return {
        "move": (
            best_child.move.uci()
            if best_child.move is not None
            else None
        ),

        "line": line,

        "forced_mate": forced_mate,

        "status": status,

        "iterations": total_iterations,

        "visits": root.visits,
    }