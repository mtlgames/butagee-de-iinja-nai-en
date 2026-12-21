"""Redrawn pictures: only the planned pictures' pixels change, and every planned picture does change."""
import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import gfx
import tim


class Gfx(unittest.TestCase):
    def test_only_planned_pixels_change(self):
        plans = gfx.plans(tim.DISC)
        for ami, new in gfx.patched().items():
            old = (tim.DISC / ami).read_bytes()
            self.assertEqual(len(old), len(new), ami)
            pos = 0
            for n, t in enumerate(tim.scan(old)):
                if n in plans[ami]:
                    self.assertEqual(old[pos:t.pix], new[pos:t.pix], f"{ami} before #{n}")
                    self.assertNotEqual(old[t.pix:t.pix + t.size], new[t.pix:t.pix + t.size], f"{ami} #{n}")
                    pos = t.pix + t.size
            self.assertEqual(old[pos:], new[pos:], f"{ami} tail")


if __name__ == "__main__":
    unittest.main()
