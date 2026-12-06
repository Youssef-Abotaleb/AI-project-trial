"""Rule and search checks. Run python -m unittest discover -s tests -v."""
import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from rules import Position, AXES, RAYS
from engine import decide, METHODS
from fixtures import fixture
from alphabeta import alphabeta
from minimax import depth_limited_minimax


class PenteTests(unittest.TestCase):
    """Test transitions independently before comparing the search routines."""

    def test_opening(self):
        """White starts centrally and obeys the optional second-move restriction."""
        s = Position(9, {}, tournament=True)
        self.assertEqual(s.moves(), [(4,4)])
        s = s.play((4,4)).play((4,5))
        self.assertFalse(s.legal((4,2)))
        self.assertTrue(s.legal((4,1)))
        with self.assertRaises(ValueError):
            s.play((4,4))

    def test_capture_each_ray(self):
        """Capturing the fifth pair wins in all eight directions."""
        for dr,dc in RAYS:
            board = {(4+dr,4+dc):-1,(4+2*dr,4+2*dc):-1,(4+3*dr,4+3*dc):1}
            s = Position(9,board,pairs=(4,0),ply=8)
            child = s.play((4,4))
            self.assertEqual((child.outcome,child.pairs,len(child.stones)),(1,(5,0),2))
            self.assertEqual(len(s.stones),3)
            self.assertEqual(child.moves(),[])

    def test_double_capture(self):
        """Black can take two pairs in one move."""
        s = Position(9,{(4,1):-1,(4,2):1,(4,3):1,(4,5):1,(4,6):1,(4,7):-1},
                     turn=-1,ply=9)
        self.assertEqual(s.play((4,4)).pairs,(0,2))

    def test_line_directions(self):
        """A five for either colour wins along each of the four axes."""
        for dr,dc in AXES:
            for side in (1,-1):
                board = {(4+i*dr,4+i*dc):side for i in (-2,-1,1,2)}
                self.assertEqual(Position(9,board,side,ply=8).play((4,4)).outcome,side)

    def test_draw(self):
        """Exhausting a small test board without a line or capture gives a draw."""
        s = Position(3,{(r,c):1 for r in range(3) for c in range(3) if (r,c)!=(0,0)},ply=8)
        self.assertEqual(s.play((0,0)).outcome,0)

    def test_lab_tree(self):
        """Reproduce Lab 6's max(min(8,2),min(5,6)) = 5."""
        tree = [[8,2],[5,6]]
        children = lambda s: s if isinstance(s,list) else []
        value = lambda s: s
        self.assertEqual(depth_limited_minimax(tree,2,True,children,value,value),5)
        self.assertEqual(alphabeta(tree,True,-math.inf,math.inf,children,value),5)

    def test_same_root(self):
        """Both methods agree on score and first optimal move; pruning saves visits."""
        for case in ("Capture fifth pair","Block a line","Win by line"):
            s, good = fixture(case,7)
            a,b = [decide(s,m,2) for m in METHODS]
            self.assertEqual(a["status"],"complete")
            self.assertIn(a["move"],good)
            self.assertEqual((a["score"],a["move"]),(b["score"],b["move"]))
            self.assertLess(b["nodes"],a["nodes"])

    def test_timeout(self):
        """Incomplete decisions never pretend a partial best move is final."""
        s,_ = fixture("Block a line",11)
        for m in METHODS:
            r = decide(s,m,3,seconds=1e-12)
            self.assertEqual((r["status"],r["move"]),("timeout",None))

