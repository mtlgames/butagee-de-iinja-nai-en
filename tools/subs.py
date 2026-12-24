"""subs.py: English subtitles of the barn radio, script/radio.tsv -> the disc's unused dummy file (asm/subs.asm).

    python -X utf8 tools/subs.py draft        # work/radio/asr.jsonl -> new rows of script/radio.tsv, en empty
    python -X utf8 tools/subs.py check        # rows without English, reading speed, block sizes

script/radio.tsv: voice (hex), start and end in seconds of the clip, jp (machine transcript, corrected), en. A row is wrapped
to two centred lines; more text than that becomes several cues that share the row's time by length.
en "-" = nothing to show (noise, music).
"""
import csv
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import font  # noqa: E402
import radio  # noqa: E402

TSV = ROOT / "script" / "radio.tsv"
ASR = ROOT / "work" / "radio" / "asr.jsonl"
DUMMY_REL = "___DUMMY.DAT"
FIELDS = ["voice", "start", "end", "jp", "en"]
BLOCK = 0x2000  # SUB_SIZE in asm/subs.asm
PROGRAMMES = 0x7A
CLIP_FRAMES = 0x80090532  # s16 per clip: the countdown's first value
FPS = 59.94
SCREEN, MAX_W = 320, 296
HOLD = 0.6  # seconds a cue may stay after the voice, if the next one leaves room
MAX_CPS = 22


def load(path=TSV):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def save(rows, path=TSV):
    lines = ["\t".join(FIELDS)] + ["\t".join(r[k] for k in FIELDS) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def width(s, widths):
    return sum(widths[ord(c) - 0x20] for c in s)


def wrap(text, widths, room=MAX_W):
    """Greedy lines of at most room px."""
    lines = [""]
    for word in text.split():
        if width(word, widths) > MAX_W:
            raise ValueError(f"word wider than a line: {word!r}")
        joined = f"{lines[-1]} {word}".strip()
        if width(joined, widths) <= room:
            lines[-1] = joined
        else:
            lines.append(word)
    return lines


def balanced(text, widths):
    """As few lines as wrap() needs, with the longest one as short as possible."""
    lines = wrap(text, widths)
    for room in range(MAX_W - 8, 60, -8):
        if max(width(w, widths) for w in text.split()) > room:
            break
        tighter = wrap(text, widths, room)
        if len(tighter) > len(lines):
            break
        lines = tighter
    return lines


def cues(rows, seconds, widths):
    """[(start, end, [line, ..])] of one clip."""
    out = []
    for r in rows:
        text = r["en"].strip()
        if text in ("", "-"):
            continue
        if not all(" " <= c <= "~" for c in text):
            raise ValueError(f"v{r['voice']}: not in the font: {text!r}")
        start, end = float(r["start"]), float(r["end"])
        if not 0 <= start < end:
            raise ValueError(f"v{r['voice']}: bad times {start}-{end}")
        lines = balanced(text, widths)
        parts = [lines[i:i + 2] for i in range(0, len(lines), 2)]
        total, at = sum(len("".join(p)) for p in parts), start
        for p in parts:
            to = at + (end - start) * len("".join(p)) / total
            out.append([at, to, p])
            at = to
    for i, c in enumerate(out):
        limit = out[i + 1][0] if i + 1 < len(out) else seconds
        c[1] = min(max(c[1] + HOLD, c[1]), max(limit, c[0]))
    return out


def block(voices, by_voice, r, widths):
    """One programme's bytes: 'SUB1', cues, texts."""
    entries, texts = [], bytearray()
    for v in dict.fromkeys(voices):
        frames = r.word(CLIP_FRAMES + 2 * r.word(radio.REMAP + 2 * v, "<h"), "<h")
        for start, end, lines in cues(by_voice.get(v, []), frames / FPS, widths):
            first, last = frames - round(start * FPS), max(0, frames - round(end * FPS))
            if first > last:
                entries.append((v, first, last, len(texts)))
                for i, line in enumerate(lines):
                    texts += b"\n" * (i > 0) + bytes([(SCREEN - width(line, widths)) // 2]) + line.encode("ascii")
                texts += b"\0"
    head = 4 + 8 * (len(entries) + 1)
    out = b"SUB1" + b"".join(struct.pack("<4H", v, a, b, head + t) for v, a, b, t in entries)
    out += struct.pack("<4H", 0xFFFF, 0, 0, 0) + texts
    if len(out) > BLOCK:
        raise ValueError(f"subtitle block of {len(out)} B, room for {BLOCK}")
    return out


def build(size, rows=None, disc=radio.DISC):
    """The dummy file's new bytes: a block per programme, the rest as it was."""
    widths, _ = font.load()
    r, by_voice = radio.Radio(disc), {}
    for row in load() if rows is None else rows:
        by_voice.setdefault(int(row["voice"], 16), []).append(row)
    data = bytearray((disc / DUMMY_REL).read_bytes())
    for p in range(PROGRAMMES):
        voices = r.voices(p) if p else []
        data[p * BLOCK:(p + 1) * BLOCK] = block(voices, by_voice, r, widths).ljust(BLOCK, b"\0")
    assert len(data) == size
    return bytes(data)


def draft(path, voices):
    """Add a row per spoken sentence for every transcribed clip of voices that has none yet; keep the rows that exist."""
    rows = load(path) if path.exists() else []
    have = {r["voice"] for r in rows}
    for line in ASR.read_text("utf-8").splitlines():
        c = json.loads(line)
        if c["voice"] in have or c["voice"] not in voices:
            continue
        have.add(c["voice"])
        part, start, end = "", None, 0
        for a, b, word in c["words"] + [[0, 0, None]]:
            if part and (word is None or part[-1] in "。!?！？" or a - end > 0.7 or b - start > 7 and part[-1] in "、,"):
                rows.append(dict(voice=c["voice"], start=f"{max(0, start):.2f}", end=f"{max(end, start + 0.4):.2f}",
                                 jp=re.sub(r"(.{1,4}?)\1{4,}", r"\1\1\1", part.strip()), en=""))  # endless screams
                part, start = "", None
            if word is not None:
                start = a if start is None else start
                part, end = part + word.replace("\t", " "), b
    save(rows, path)
    print(f"{len(rows)} rows, {len(have)} clips")


def report(rows):
    """Print the lines that go by too fast; return the rows without English."""
    todo = [x for x in rows if not x["en"].strip()]
    fast = [x for x in rows if len(x["en"]) > 12 and
            len(x["en"]) / (float(x["end"]) - float(x["start"]) + HOLD) > MAX_CPS]
    for x in fast[:40]:
        print(f"fast\tv{x['voice']}\t{x['start']}-{x['end']}\t{x['en']}")
    print(f"{len(rows)} rows, {len(todo)} without English, {len(fast)} over {MAX_CPS} characters/s")
    return todo


def check():
    widths, _ = font.load()
    rows, r = load(), radio.Radio()
    todo = report(rows)
    by_voice = {}
    for x in rows:
        by_voice.setdefault(int(x["voice"], 16), []).append(x)
    sizes = [len(block(r.voices(p), by_voice, r, widths)) for p in range(1, PROGRAMMES)]
    print(f"largest block {max(sizes)} of {BLOCK} B")
    return len(todo)


if __name__ == "__main__":
    if sys.argv[1:] == ["draft"]:
        r = radio.Radio()
        draft(TSV, {f"{v:04x}" for p in range(1, PROGRAMMES) for v in r.voices(p)})
    elif sys.argv[1:] == ["check"]:
        sys.exit(bool(check()))
    else:
        sys.exit(__doc__)
