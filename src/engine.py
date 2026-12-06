"""Connect the Lab 6 next_states and utility callbacks to a Pente board."""
import math
from time import perf_counter
from minimax import depth_limited_minimax
from alphabeta import alphabeta
from heuristic import evaluate

METHODS = ("Minimax", "Alpha-beta")


def decide(state, method, depth=2, seconds=8):
    """Choose one move; count recursive visits and return a labelled timeout."""
    if state.outcome is not None or method not in METHODS:
        raise ValueError("Select a live position and a supported method.")
    if depth not in (1, 2, 3) or seconds <= 0:
        raise ValueError("Depth must be 1–3 and the time limit must be positive.")
    start = perf_counter()
    nodes = 1  # The root loop below examines the starting board.
    horizon = state.ply + depth

    def next_states(board):
        """Count a visit. Generate children lazily so skipped boards cost no copies."""
        nonlocal nodes
        nodes += 1
        if perf_counter()-start >= seconds:
            raise TimeoutError
        if board.outcome is not None:
            return []
        if board.ply == horizon:
            # [] activates the lab alpha-beta leaf test. A lazy iterator lets the
            # unchanged minimax cell reach its own depth-zero evaluation branch.
            return [] if method == "Alpha-beta" else iter(())
        return (board.play(move) for move in board.moves())

    best_move, best_value = None, None
    alpha, beta = -math.inf, math.inf
    timed_out = False
    try:
        for move in state.moves():
            child = state.play(move)
            is_max = child.turn == 1
            if method == "Minimax":
                value = depth_limited_minimax(child, depth-1, is_max, next_states, evaluate, evaluate)
            else:
                value = alphabeta(child, is_max, alpha, beta, next_states, evaluate)
            # Same first-best tie rule as the lab's looks_ahead player.
            if best_value is None or (state.turn == 1 and value > best_value) or (state.turn == -1 and value < best_value):
                best_move, best_value = move, value
            if state.turn == 1:
                alpha = max(alpha, best_value)
            else:
                beta = min(beta, best_value)
    except TimeoutError:
        best_move, best_value, timed_out = None, None, True
    return dict(method=method, move=best_move, score=best_value, nodes=nodes,
                ms=round((perf_counter()-start)*1000,3), depth=depth,
                status="timeout" if timed_out else "complete")

