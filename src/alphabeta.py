"""BUE Lab 6 Exercise 2, with its four TODOs filled from lab pseudocode 2."""
import math


def alphabeta(state, is_max, alpha, beta, next_states, utility):
    """The minimax value of state, skipping branches that cannot change the decision.
    alpha: MAX's best option on the path to the root. beta: MIN's best option on the path to the root."""
    children = next_states(state)
    if not children:
        return utility(state)
    if is_max:
        best = -math.inf
        for child in children:
            best = max(best, alphabeta(child, False, alpha, beta, next_states, utility))
            alpha = max(alpha, best)
            if alpha >= beta:
                break
    else:
        best = math.inf
        for child in children:
            best = min(best, alphabeta(child, True, alpha, beta, next_states, utility))
            beta = min(beta, best)
            if alpha >= beta:
                break
    return best

