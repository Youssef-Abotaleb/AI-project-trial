"""Pente rules. Coordinates are zero-based (row, column); captures count pairs."""
from dataclasses import dataclass

AXES = ((0, 1), (1, 0), (1, 1), (1, -1))
RAYS = AXES + tuple((-r, -c) for r, c in AXES)


@dataclass
class Position:
    """Board, turn, captured pairs, move count, opening variant and outcome."""
    size: int
    stones: dict
    turn: int = 1
    pairs: tuple = (0, 0)
    ply: int = 0
    tournament: bool = False
    outcome: int | None = None  # 1 = White, -1 = Black, 0 = draw

    def inside(self, r, c):
        """Check board bounds."""
        return 0 <= r < self.size and 0 <= c < self.size

    def legal(self, move):
        """Test occupancy, opening restrictions and terminal status."""
        r, c = move
        mid = self.size // 2
        if self.outcome is not None or not self.inside(r, c) or move in self.stones:
            return False
        distance = max(abs(r - mid), abs(c - mid))
        if self.ply == 0:
            return distance == 0
        return not (self.tournament and self.ply == 2 and distance < 3)

    def moves(self):
        """List every legal placement in stable, centre-first order."""
        mid = self.size // 2
        moves = [(r, c) for r in range(self.size) for c in range(self.size)
                 if self.legal((r, c))]
        return sorted(moves, key=lambda cell: abs(cell[0]-mid) + abs(cell[1]-mid))

    def play(self, move):
        """Return a new state after simultaneous captures, win and draw checks."""
        if not self.legal(move):
            raise ValueError("Illegal placement: check occupancy, opening and game outcome.")
        board = self.stones.copy()
        r, c = move
        side = self.turn
        board[move] = side
        captured = []
        for dr, dc in RAYS:
            first = (r + dr, c + dc)
            second = (r + 2*dr, c + 2*dc)
            anchor = (r + 3*dr, c + 3*dc)
            if board.get(first) == board.get(second) == -side and board.get(anchor) == side:
                captured.extend((first, second))
        for cell in captured:
            del board[cell]
        counts = list(self.pairs)
        counts[0 if side == 1 else 1] += len(captured) // 2
        win = max(counts) >= 5
        for dr, dc in AXES:
            length = 1
            for sign in (-1, 1):
                rr, cc = r + sign*dr, c + sign*dc
                while board.get((rr, cc)) == side:
                    length += 1
                    rr += sign*dr
                    cc += sign*dc
            win |= length >= 5
        result = side if win else (0 if len(board) == self.size**2 else None)
        return Position(self.size, board, -side, tuple(counts), self.ply+1,
                        self.tournament, result)

