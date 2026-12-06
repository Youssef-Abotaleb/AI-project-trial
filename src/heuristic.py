"""White-positive evaluation. Terminal scores dominate every nonterminal score."""
from rules import AXES

WIN = 1000000
WEIGHTS = (0, 1, 9, 80, 1200)


def evaluate(state):
    """Score each maximal run once, weighting open ends and accumulated captures."""
    if state.outcome is not None:
        return WIN * state.outcome
    white, black = state.pairs
    score = 60 * (white**2 - black**2)
    board = state.stones
    for (r, c), side in board.items():
        for dr, dc in AXES:
            before = (r-dr, c-dc)
            if board.get(before) == side:
                continue
            rr, cc = r+dr, c+dc
            length = 1
            while board.get((rr, cc)) == side:
                length += 1
                rr, cc = rr+dr, cc+dc
            openings = int(state.inside(*before) and before not in board)
            openings += int(state.inside(rr, cc) and (rr, cc) not in board)
            score += side * WEIGHTS[min(length, 4)] * openings
            # An exposed pair can be captured if the opposite end is anchored.
            if length == 2 and openings == 1 and -side in (board.get(before), board.get((rr, cc))):
                score -= side * 45
    return max(-WIN+1, min(WIN-1, score))

