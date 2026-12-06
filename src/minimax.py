"""BUE Lab 6: the supplied fixed-ply minimax function, verbatim."""
import math


def depth_limited_minimax(state, depth, is_max, next_states, utility, evaluate):
    """Minimax that looks only `depth` moves ahead (Lecture 6: minimax to a fixed ply depth).
    At the depth limit it uses evaluate(state): an estimate, not the real value."""
    children = next_states(state)
    if not children:                         # the game is over: the real value
        return utility(state)
    if depth == 0:                           # stop looking: estimate
        return evaluate(state)
    if is_max:
        best = -math.inf
        for child in children:
            best = max(best, depth_limited_minimax(child, depth - 1, False, next_states, utility, evaluate))
    else:
        best = math.inf
        for child in children:
            best = min(best, depth_limited_minimax(child, depth - 1, True, next_states, utility, evaluate))
    return best

