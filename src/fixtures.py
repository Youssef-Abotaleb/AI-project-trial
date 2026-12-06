"""Load portable, centre-relative teaching positions; tactical counters are supplied."""
import json
from pathlib import Path
from rules import Position

CASES = json.loads((Path(__file__).resolve().parents[1]/"data"/"positions.json").read_text())


def fixture(name, size, tournament=False):
    """Build a new game or a synthetic tactical snapshot, plus expected best moves."""
    if name not in CASES or size not in (7, 9, 11, 19):
        raise ValueError("Unsupported case or board size.")
    config = CASES[name]
    mid = size // 2
    board = {(r+mid, c+mid): side for key, side in (("white", 1), ("black", -1))
             for r, c in config.get(key, [])}
    expected = {(r+mid, c+mid) for r, c in config.get("expected", [])}
    return Position(size, board, pairs=tuple(config.get("pairs", [0, 0])),
                    ply=10 if board else 0, tournament=tournament), expected

