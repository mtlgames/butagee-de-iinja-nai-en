"""insert.py: turn script/*.json English into patched disc files (engine hook, font, strings). Used by build.py.

`en` notation: ASCII; "\\n" = newline (18 px pitch); "{x:NN}" = move the pen to NN px from the string's x (1-255);
font symbols such as ♪ ☆ ￥ and U+3000 stay Shift-JIS (18 px cells). A string longer than its slot goes to the bank and
the slot keeps a 3-byte reference, so no pointer changes. Format: docs/re/engine.md.
"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import extract
import font
from tbl import Table

ASM = ROOT / "asm" / "text.asm"
HOOK, HOOK_END = 0x80029F2C, 0x8002A6A8  # the draw routine plus the dead twin after it
FONT_COPIES = 19
FONT_AMI, FONT_OFF = "D/MAP/BUTACONF.AMI", 0x12E20 + 8 + 44 + 12

BIOS_GROUPS = {"save_title", "pig_name_bios"}  # drawn by the console's memory card screen: fullwidth only
BIOS_NAME_CELLS = 9
TITLE_DIGITS = (0x22, 0x24, 0x2A, 0x2C, 0x30, 0x32, 0x38, 0x3A)  # poked by 0x8002e498
TIME_DIGITS = (0, 2, 12, 14, 20, 22)  # poked by 0x8002c74c / 0x8004c3a4
PEN_RE = re.compile(r"\{x:(\d+)\}")
SPACE = b"\x81\x40"


def load_script(script_dir=extract.SCRIPT_DIR):
    return [e for p in sorted(script_dir.glob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))]


def encode(text, tbl):
    """English -> engine bytes (no terminator)."""
    out, pos = bytearray(), 0
    while pos < len(text):
        m = PEN_RE.match(text, pos)
        if m:
            x = int(m[1])
            if not 1 <= x <= 255:
                raise ValueError(f"pen position out of range in {text!r}")
            out += bytes((2, x))
            pos = m.end()
            continue
        ch = text[pos]
        if ch == "\n" or " " <= ch <= "~":
            out.append(ord(ch))
        else:
            out += tbl.encode(ch)
        pos += 1
    return bytes(out)


def encode_bios(entry, text):
    raw = "".join(chr(ord(c) + 0xFEE0) if "!" <= c <= "~" else "\u3000" if c == " " else c for c in text)
    raw = raw.encode("cp932")
    if entry["group"] == "pig_name_bios":
        if len(raw) > BIOS_NAME_CELLS * 2:
            raise ValueError(f"{entry['id']}: over {BIOS_NAME_CELLS} characters for the memory card title: {text!r}")
        return raw + SPACE * (BIOS_NAME_CELLS - len(raw) // 2)  # the game copies a fixed 18 bytes
    if len(raw) != entry["raw_len"]:
        raise ValueError(f"{entry['id']}: must stay {entry['raw_len'] // 2} characters, got {len(raw) // 2}")
    return raw


def check_pokes(entry, raw):
    """Cells the game overwrites with digits must stay blank fullwidth cells at the same byte offsets."""
    offs = {"save_title": TITLE_DIGITS, "time_label": TIME_DIGITS}.get(entry["group"], ())
    for off in offs:
        if raw[off:off + 2] != SPACE:
            raise ValueError(f"{entry['id']}: byte {off:#x} must be a fullwidth space (runtime digit)")


class Bank:
    """Long strings, after the hook code. 14-bit offsets, both bytes with bit 7 set so they are never NUL."""

    def __init__(self):
        self.data, self.seen = bytearray(), {}

    def ref(self, raw):
        if raw not in self.seen:
            self.seen[raw] = len(self.data)
            self.data += raw + b"\0"
        off = self.seen[raw]
        assert off < 0x4000
        return bytes((1, 0x80 | off >> 7, 0x80 | off & 0x7F))


def assemble(exe, widths, bank, tmp):
    """Run armips over a copy of the EXE; return the patched bytes."""
    tmp.mkdir(parents=True, exist_ok=True)
    out, wbin, bbin = tmp / "hook.exe", tmp / "widths.bin", tmp / "bank.bin"
    out.write_bytes(exe)
    wbin.write_bytes(bytes(widths))
    bbin.write_bytes(bank)
    names = [("EXE_OUT", out), ("WIDTHS_BIN", wbin), ("BANK_BIN", bbin)]
    cmd = [str(ROOT / "tools/armips/armips.exe" if sys.platform == "win32" else ROOT / "tools/armips/armips"),
           str(ASM), "-erroronwarning"]
    for name, path in names:
        cmd += ["-strequ", name, path.resolve().as_posix()]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"armips failed (bank {len(bank)} B):\n{r.stdout}{r.stderr}")
    return out.read_bytes()


def patched_files(texts, tmp, disc=extract.DISC_ORIG):
    """texts: {id: English}. Return ({relative path: new bytes}, bank bytes used)."""
    tbl = Table.load(extract.TBL_PATH)
    entries = {e["id"]: e for e in load_script()}
    files = {rel: bytearray((disc / rel).read_bytes()) for rel in (extract.EXE_REL, extract.MAP_REL)}
    bank = Bank()
    for sid, text in texts.items():
        e = entries[sid]
        if e["status"] == "data":
            raise ValueError(f"{sid} is data, not text")
        raw = encode_bios(e, text) if e["group"] in BIOS_GROUPS else encode(text, tbl)
        check_pokes(e, raw)
        if len(raw) >= e["slot_len"]:
            if e["group"] in BIOS_GROUPS or e["group"] == "time_label":
                raise ValueError(f"{sid}: {len(raw)} B does not fit its {e['slot_len']} B slot")
            raw = bank.ref(raw)
        off = int(e["off"], 16)
        files[e["file"]][off:off + e["slot_len"]] = raw.ljust(e["slot_len"], b"\0")

    widths, pix = font.load()
    files[extract.EXE_REL] = assemble(bytes(files[extract.EXE_REL]), widths, bytes(bank.data), tmp)

    atlas = (disc / FONT_AMI).read_bytes()[FONT_OFF:FONT_OFF + 0x8000]
    new_atlas, copies = font.patch_atlas(atlas, pix), 0
    for ami in sorted(disc.rglob("*.AMI")):
        data = ami.read_bytes()
        n = data.count(atlas)
        if n:
            files[ami.relative_to(disc).as_posix()] = data.replace(atlas, new_atlas)
            copies += n
    assert copies == FONT_COPIES, f"patched {copies} font copies, expected {FONT_COPIES}"
    assert struct.unpack_from("<I", atlas)[0]  # not a blank region
    for rel, data in files.items():
        assert len(data) == (disc / rel).stat().st_size, f"{rel} changed size"
    return {rel: bytes(data) for rel, data in files.items()}, len(bank.data)


def marker_texts(ruler=False):
    """Every string replaced by its file offset plus filler (or, with ruler, digits of known width)."""
    out = {}
    for e in load_script():
        if e["status"] == "data":
            continue
        tag = f"{int(e['off'], 16):x}"
        room = e["slot_len"] - 1
        if e["group"] == "save_title":
            text = "MARKER".ljust(17) + "\u3000\u3000h \u3000\u3000m\u3000\u3000s(\u3000\u3000)"
        elif e["group"] == "pig_name_bios":
            text = tag
        elif e["group"] == "time_label":
            text = "\u3000\u3000h {x:50}{x:50}{x:50}\u3000\u3000m {x:104}\u3000\u3000s"
        elif ruler:
            text = "1234567890" * 5
        else:
            text = f"[{tag}] The quick brown fox jumps over the lazy dog"
            text = text[:room] if room >= len(tag) + 2 else tag[:room]
        out[e["id"]] = text
    return out


def script_texts():
    return {e["id"]: e["en"] for e in load_script() if e["en"] and e["status"] != "data"}
