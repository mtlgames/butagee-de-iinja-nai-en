"""Radio subtitles (tools/subs.py): cue timing, wrapping and the block asm/subs.asm reads."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import subs  # noqa: E402

WIDTHS = [8] * 96


class FakeRadio:
    def word(self, a, fmt="<I"):
        return 1 if a >= subs.radio.REMAP and a < subs.CLIP_FRAMES else 600  # clip 1, 600 frames


def row(start, end, en):
    return dict(voice="0001", start=str(start), end=str(end), jp="", en=en)


class SubsTest(unittest.TestCase):
    def test_long_text_becomes_cues_of_two_lines_that_follow_each_other(self):
        got = subs.cues([row(0, 6, "word " * 30)], 10, WIDTHS)
        self.assertGreater(len(got), 1)
        self.assertEqual(" ".join(" ".join(c[2]) for c in got).split(), ["word"] * 30)
        for a, b in zip(got, got[1:]):
            self.assertEqual(a[1], b[0])
        for _, _, lines in got:
            self.assertLessEqual(len(lines), 2)
            self.assertLessEqual(max(subs.width(x, WIDTHS) for x in lines), subs.MAX_W)

    def test_hold_stops_at_the_next_cue_and_the_clip_end(self):
        got = subs.cues([row(0, 1, "a"), row(1.2, 9.9, "b")], 10, WIDTHS)
        self.assertEqual([c[:2] for c in got], [[0, 1.2], [1.2, 10]])

    def test_untranslated_and_dash_rows_show_nothing(self):
        self.assertEqual(subs.cues([row(0, 1, ""), row(1, 2, "-")], 10, WIDTHS), [])

    def test_text_outside_the_font_is_refused(self):
        with self.assertRaises(ValueError):
            subs.cues([row(0, 1, "caf\u00e9")], 10, WIDTHS)

    def test_block_layout(self):
        b = subs.block([1], {1: [row(0, 1, "ab"), row(5, 6, "cd")]}, FakeRadio(), WIDTHS)
        self.assertEqual(b[:4], b"SUB1")
        v, first, last, at = struct.unpack_from("<4H", b, 4)
        self.assertEqual((v, first, last), (1, 600, 600 - round(1.6 * subs.FPS)))
        self.assertEqual(b[at:at + 4], bytes([(320 - 16) // 2]) + b"ab\0")
        self.assertEqual(struct.unpack_from("<H", b, 20)[0], 0xFFFF)

    def test_block_size_is_checked(self):
        rows = [row(i / 40, (i + 1) / 40, "x" * 30) for i in range(300)]
        with self.assertRaises(ValueError):
            subs.block([1], {1: rows}, FakeRadio(), WIDTHS)


if __name__ == "__main__":
    unittest.main()
