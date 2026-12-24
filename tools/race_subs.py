"""race_subs.py: English subtitles of the race commentary, script/race.tsv, and of the pig select screen's voices,
script/select.tsv -> a block each in the dummy file (asm/race_subs.asm).

    python -X utf8 tools/race_subs.py draft   # work/radio/asr.jsonl -> new rows of script/race.tsv, en empty
    python -X utf8 tools/race_subs.py check   # rows without English, reading speed, block size

Both have the columns of script/radio.tsv (tools/subs.py).
"""
import struct
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import font  # noqa: E402
import radio  # noqa: E402
import subs  # noqa: E402

TSV = ROOT / "script" / "race.tsv"
OFFSET, SIZE = 0x100000, 0x1B000  # RACE_OFF, RACE_SIZE in asm/subs.asm
SELECT_TSV = ROOT / "script" / "select.tsv"
SELECT_OFFSET, SELECT_SIZE = 0x11B000, 0x5000  # SELECT_OFF, SELECT_SIZE
BLOCKS = (TSV, OFFSET, SIZE), (SELECT_TSV, SELECT_OFFSET, SELECT_SIZE)
CODE, CELL_H = 0x600, 18
FIRST_CODE = 0x80


def cells(pix):
    """The 96 glyphs with a one pixel outline, 16x18 4bpp: 0 clear, 1 outline, 2-15 the letter's greys."""
    out = bytearray()
    level = {15: 0, 0: 15}  # the game font's palette (font.py): 15 clear, 1-14 dark to light, 0 white
    for g in range(96):
        gx, gy = g % 16 * 16, g // 16 * 16
        ink = {(x + 1, y + 1): v for y in range(16) for x in range(16)
               if (v := level.get(p := pix[(gy + y) * 256 + gx + x], p)) > 2}  # fainter ones only smear the outline
        if any(x > 14 for x, _ in ink):
            raise ValueError(f"glyph {chr(g + 32)!r} is too wide for an outlined cell")
        for y in range(CELL_H):
            row = 0
            for x in range(16):
                near = any((x + dx, y + dy) in ink for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                row |= (round(15 * (ink[x, y] / 15) ** 0.6) if (x, y) in ink else int(near)) << 4 * x
            out += struct.pack("<Q", row)
    return bytes(out)


def pack(lines):
    """Byte-pair encoding: (encoded lines, the 128 dictionary strings). A code never stands for part of another line."""
    seqs = [list(line.encode("ascii")) for line in lines]
    strings = {}
    for code in range(FIRST_CODE, 0x100):
        pairs = Counter(p for s in seqs for p in zip(s, s[1:]))
        best, n = pairs.most_common(1)[0] if pairs else (None, 0)
        if n < 4:
            break
        strings[code] = b"".join(strings.get(c, bytes([c])) for c in best)
        for i, s in enumerate(seqs):
            if len(s) > 1:
                t, k = [], 0
                while k < len(s):
                    hit = tuple(s[k:k + 2]) == best
                    t.append(code if hit else s[k])
                    k += 1 + hit
                seqs[i] = t
    return [bytes(s) for s in seqs], [strings.get(c, b"") for c in range(FIRST_CODE, 0x100)]


def block(code, rows, r, widths, pix, size=SIZE):
    """One scene's bytes: code, font, dictionary, texts, cues."""
    by_voice = {}
    for row in rows:
        by_voice.setdefault(int(row["voice"], 16), []).append(row)
    entries = []
    for v in sorted(by_voice):
        frames = r.word(subs.CLIP_FRAMES + 2 * r.word(radio.REMAP + 2 * v, "<h"), "<h")
        for start, end, lines in subs.cues(by_voice[v], frames / subs.FPS, widths):
            first, last = frames - round(start * subs.FPS), max(0, frames - round(end * subs.FPS))
            if first > last:
                entries.append((v, first, last, tuple(lines)))
    lines = list(dict.fromkeys(line for e in entries for line in e[3]))
    packed, strings = pack(lines)
    packed = dict(zip(lines, packed))
    data, offsets = bytearray(0x104), {}
    for i, s in enumerate(strings):
        struct.pack_into("<H", data, 2 * i, len(data))
        data += s + b"\0"
    for text in dict.fromkeys(e[3] for e in entries):
        offsets[text] = len(data)
        data += b"\n".join(bytes([(subs.SCREEN - subs.width(s, widths)) // 2]) + packed[s] for s in text) + b"\0"
    if len(data) > 0x10000:
        raise ValueError(f"race subtitle texts of {len(data)} B, their offsets have 16 bits")
    data += b"\0" * (-len(data) % 4)
    struct.pack_into("<I", data, 0x100, len(data))
    data += b"".join(struct.pack("<4H", v, a, b, offsets[t]) for v, a, b, t in entries)
    data += struct.pack("<4H", 0xFFFF, 0, 0, 0)
    assert len(code) == CODE
    out = code + cells(pix) + data
    if len(out) > size:
        raise ValueError(f"subtitle block of {len(out)} B, room for {size}")
    return out


def main(argv):
    if argv == ["draft"]:
        subs.draft(TSV, {f"{v:04x}" for v in radio.race_voices()})
    elif argv == ["check"]:
        widths, pix = font.load()
        todo = []
        for tsv, _, size in BLOCKS:
            rows = subs.load(tsv)
            todo += subs.report(rows)
            print(f"{tsv.stem} block {len(block(bytes(CODE), rows, radio.Radio(), widths, pix, size))} of {size} B")
        return bool(todo)
    else:
        return __doc__


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
