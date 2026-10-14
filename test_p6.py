import chess

from src.mcts import (
    Node,
    run_iteration,
    prove_mate,
    find_proven_root_move,
    extract_mate_line,
    verify_mate_line,
)

FEN = "7k/3Q2pp/4r3/8/8/8/3r3P/6K1 w - - 0 1"


def print_tree(node, attacker, remaining_plies, indent=""):
    proof = prove_mate(
        node,
        attacker,
        remaining_plies,
    )

    move_name = (
        node.move.uci()
        if node.move is not None
        else "ROOT"
    )

    print(
        indent
        + f"{move_name} | "
        + f"turn={'W' if node.board.turn == chess.WHITE else 'B'} | "
        + f"children={len(node.children)} | "
        + f"unexpanded={len(node.unexpanded_moves)} | "
        + f"proof={proof} | "
        + f"stored={node.proof}"
    )

    if remaining_plies <= 0:
        return

    for child in node.children:
        print_tree(
            child,
            attacker,
            remaining_plies - 1,
            indent + "    ",
        )


# ============================================================
# BUILD MCTS TREE
# ============================================================

board = chess.Board(FEN)

attacker = board.turn
total_search_plies = 6

root = Node(
    board=board.copy()
)

for i in range(2000):
    run_iteration(
        root,
        attacker,
        total_search_plies,
    )


# ============================================================
# ROOT PROOF
# ============================================================

print()
print("=" * 70)
print("ROOT")
print("=" * 70)

root_result = prove_mate(
    root,
    attacker,
    total_search_plies,
)

print("Root proof:", root_result)
print("Root stored proof:", root.proof)
print("Root children:", len(root.children))
print("Root unexpanded:", len(root.unexpanded_moves))


# ============================================================
# ROOT CHILDREN
# ============================================================

print()
print("=" * 70)
print("ROOT CHILDREN")
print("=" * 70)

for child in root.children:

    result = prove_mate(
        child,
        attacker,
        total_search_plies - 1,
    )

    print(
        "Move:",
        child.move.uci(),
        "| proof:",
        result,
        "| stored:",
        child.proof,
        "| visits:",
        child.visits,
        "| children:",
        len(child.children),
        "| unexpanded:",
        len(child.unexpanded_moves),
    )


# ============================================================
# FIND PROVEN ROOT MOVE
# ============================================================

print()
print("=" * 70)
print("FIND PROVEN ROOT MOVE")
print("=" * 70)

proven_child = find_proven_root_move(
    root,
    attacker,
    total_search_plies,
)

print(
    "Proven root move:",
    proven_child.move.uci()
    if proven_child is not None
    else None
)


# ============================================================
# PRINT TREE UNDER Qc8
# ============================================================

qc8 = None

for child in root.children:
    if child.move.uci() == "d7c8":
        qc8 = child
        break

print()
print("=" * 70)
print("TREE UNDER Qc8")
print("=" * 70)

if qc8 is None:
    print("Qc8 was NOT expanded.")
else:
    print_tree(
        qc8,
        attacker,
        total_search_plies - 1,
    )


# ============================================================
# EXTRACT LINE
# ============================================================

print()
print("=" * 70)
print("EXTRACT MATE LINE")
print("=" * 70)

if qc8 is not None:

    qc8_proof = prove_mate(
        qc8,
        attacker,
        total_search_plies - 1,
    )

    print("Qc8 proof:", qc8_proof)
    print("Qc8 stored proof:", qc8.proof)

    line = extract_mate_line(
        qc8,
        attacker,
        total_search_plies - 1,
    )

    complete_line = [qc8.move.uci()] + line

    print("Extracted line:", line)
    print("Complete line:", complete_line)

    print(
        "Verified:",
        verify_mate_line(
            board,
            complete_line,
        ),
    )