"""Encoder and width gate: budgets fill exactly, overflow is caught, strings the game measures stay in their slot."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import box_gate
import extract
import font
import insert
from tbl import Table


class Insert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.widths, _ = font.load()
        cls.boxes = insert.load_boxes()
        cls.entries = {e["id"]: e for e in insert.load_script()}

    def test_fill_is_exact(self):
        for px, _ in self.boxes.values():
            self.assertEqual(insert.line_width(insert.fill(px), self.widths), px)

    def test_encode(self):
        tbl = Table.load(extract.TBL_PATH)
        self.assertEqual(insert.encode("A\n{x:40}b", tbl, self.widths), b"A\n\x02\x28b")
        pad = (100 - insert.line_width("Feed", self.widths)) // 2
        self.assertEqual(insert.encode("{c:100}Feed", tbl, self.widths), bytes((2, pad)) + b"Feed")
        with self.assertRaises(ValueError):
            insert.encode("{x:256}a", tbl, self.widths)

    def test_overflow_is_reported(self):
        e = self.entries["map_000778"]  # 54 px, one line
        check = lambda text: box_gate.overflows(e, text, self.boxes, self.widths)
        self.assertEqual(check(insert.fill(54)), [])
        self.assertEqual(len(check(insert.fill(54) + "i")), 1)
        self.assertEqual(len(check("a\nb")), 1)

    def test_time_label_keeps_the_digit_bytes(self):
        tbl, e = Table.load(extract.TBL_PATH), self.entries["exe_0056a4"]
        raw = insert.encode_time(e, insert.TIME_LABEL, tbl, self.widths, lambda _: b"\x01\x80\x80")
        insert.check_pokes(e, raw)
        self.assertEqual(len(raw), 27)
        with self.assertRaises(ValueError):
            insert.encode_time(e, "hours", tbl, self.widths, lambda _: b"\x01\x80\x80")

    def test_long_pig_name_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            insert.patched_files({"exe_006628": "i" * 19}, Path(tmp))


if __name__ == "__main__":
    unittest.main()
