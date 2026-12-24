"""Race subtitles (tools/race_subs.py): every line survives the packing, read back the way asm/race_subs.asm does."""
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import font  # noqa: E402
import race_subs  # noqa: E402
import radio  # noqa: E402
import subs  # noqa: E402


def unpack(data, a):
    """rs_render: lines of (x, text) at offset a."""
    lines = []
    while True:
        x, a, text = data[a], a + 1, b""
        while data[a] not in (0, 0x0A):
            c, a = data[a], a + 1
            if c & 0x80:
                s = struct.unpack_from("<H", data, 2 * (c & 0x7F))[0]
                text += data[s:data.index(b"\0", s)]
            else:
                text += bytes([c])
        lines.append((x, text.decode("ascii")))
        a += 1
        if data[a - 1] == 0:
            return lines


class RaceSubsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.widths, cls.pix = font.load()
        cls.r = radio.Radio()

    def test_every_voice_has_its_text_back(self):
        for (tsv, _, size), voices in zip(race_subs.BLOCKS, (radio.race_voices(), radio.select_voices())):
            with self.subTest(tsv.stem):
                self.read_back(subs.load(tsv), size, voices)

    def read_back(self, rows, size, voices):
        out = race_subs.block(bytes(race_subs.CODE), rows, self.r, self.widths, self.pix, size)
        data = out[race_subs.CODE + 96 * 16 * race_subs.CELL_H // 2:]
        want = {}
        for row in rows:
            if row["en"] != "-":
                want.setdefault(int(row["voice"], 16), []).append(row["en"])
        got, a = {}, struct.unpack_from("<I", data, 0x100)[0]
        while (cue := struct.unpack_from("<4H", data, a))[0] != 0xFFFF:
            lines = unpack(data, cue[3])
            for x, text in lines:
                self.assertTrue(12 <= x and x + subs.width(text, self.widths) <= 308, text)
            got.setdefault(cue[0], []).append(" ".join(t for _, t in lines))
            self.assertGreater(cue[1], cue[2])
            a += 8
        self.assertEqual({v: " ".join(t) for v, t in got.items()}, {v: " ".join(t) for v, t in want.items()})
        self.assertEqual({int(row["voice"], 16) for row in rows}, set(voices))

    def test_constants_match_the_assembly(self):
        asm = (ROOT / "asm" / "subs.asm").read_text("utf-8")
        got = {k: int(v, 16) for k, v in re.findall(r"^((?:RACE|SELECT)_(?:OFF|SIZE))\s+equ (0x[0-9A-F]+)", asm, re.M)}
        self.assertEqual(got, {"RACE_OFF": race_subs.OFFSET, "RACE_SIZE": race_subs.SIZE,
                               "SELECT_OFF": race_subs.SELECT_OFFSET, "SELECT_SIZE": race_subs.SELECT_SIZE})
        self.assertLessEqual(subs.PROGRAMMES * subs.BLOCK, race_subs.OFFSET)
        self.assertLessEqual(race_subs.OFFSET + race_subs.SIZE, race_subs.SELECT_OFFSET)


if __name__ == "__main__":
    unittest.main()
