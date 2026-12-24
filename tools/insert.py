"""insert.py: turn script/*.json English into patched disc files (engine hook, font, strings). Used by build.py.

`en` notation: ASCII; "\\n" = newline (18 px pitch); "{x:NN}" = move the pen to NN px from the string's x (1-255);
"{c:NN}" at a line's start = centre that line in NN px; font symbols such as ♪ ☆ ￥ and U+3000 stay Shift-JIS (18 px cells). A string longer than its slot goes to the bank and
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
import gfx
import race_subs
import radio
import subs
from tbl import Table

ASM = ROOT / "asm" / "text.asm"
BOXES = ROOT / "docs" / "boxes.tsv"
HOOK, HOOK_END = 0x80029F2C, 0x8002A6A8  # the draw routine plus the dead twin after it
# Expected original bytes at fixed single-word hook sites in SLPS_011.69 (RAM -> little-endian bytes).
HOOK_ORIG = {
    0x8001886C: bytes.fromhex("b3010224"),  # addiu v0, zero, 0x1b3 (file name search: entries)
    0x8002E508: bytes.fromhex("0e000526"),  # addiu a1, s0, 0x0e (BIOS title pig name offset)
    0x80037C48: bytes.fromhex("f2e1000c"),  # jal 0x800387c8 (pig select, after its loads)
    0x800387B0: bytes.fromhex("e1dd010c"),  # jal DrawOTag 0x80077784 (pig select)
    0x8003A190: bytes.fromhex("0573000c"),  # jal PLAY 0x8001cc14 (pig select, slogan)
    0x8003A6E4: bytes.fromhex("0573000c"),  # jal PLAY 0x8001cc14 (pig select, prompt)
    0x8005EEE8: bytes.fromhex("9db6010c"),  # jal strlen (pig name centring #1a)
    0x8005EF28: bytes.fromhex("9db6010c"),  # jal strlen (pig name centring #1b)
    0x8005F060: bytes.fromhex("9db6010c"),  # jal strlen (pig name centring #2a)
    0x8005F0A4: bytes.fromhex("9db6010c"),  # jal strlen (pig name centring #2b)
    0x8005F408: bytes.fromhex("9db6010c"),  # jal strlen (pig name centring #3a)
    0x8005F450: bytes.fromhex("9db6010c"),  # jal strlen (pig name centring #3b)
    0x80096180: bytes.fromhex("92940000"),  # kanji entry 0 (白, unused; repurposed as ring state)
}
MAP_HOOK_ORIG = {  # the same for D/BIN/MAP.BIN: the barn radio
    0x800C58F8: bytes.fromhex("6816030c"),  # jal CHOOSE 0x800c59a0
    0x800C592C: bytes.fromhex("c616030c"),  # jal STEP 0x800c5b18
    0x800C60F0: bytes.fromhex("0573000c"),  # jal PLAY 0x8001cc14
}
RACE_HOOK_ORIG = {  # D/BIN/RACE.BIN: the race commentary
    0x800C6970: bytes.fromhex("e1dd010c"),  # jal DrawOTag 0x80077784
    0x800D9390: bytes.fromhex("006e000c"),  # jal malloc 0x8001b800
    0x800DA674: bytes.fromhex("0573000c"),  # jal PLAY 0x8001cc14
}
RACE_REL = "D/BIN/RACE.BIN"
BANK = 0x6780 # file offset of the commentary table; asm/text.asm has the RAM address
FONT_COPIES = 19
FONT_AMI, FONT_OFF = "D/MAP/BUTACONF.AMI", 0x12E20 + 8 + 44 + 12

BIOS_GROUPS = {"save_title", "pig_name_bios"}  # drawn by the console's memory card screen: fullwidth only
BIOS_NAME_CELLS = 9
IN_SLOT = {"time_label", "pig_name_main", "pig_name_all"}  # code writes into them or measures them: no bank reference
TITLE_DIGITS = (0x22, 0x24, 0x2A, 0x2C, 0x30, 0x32, 0x38, 0x3A)  # poked by 0x8002e498
TIME_DIGITS = (0, 2, 4, 12, 14, 20, 22)  # poked by 0x8002c74c / 0x8004c3a4
PEN_RE = re.compile(r"\{x:(\d+)\}")
TIME_RE = re.compile("\u3000{3}(\\{x:[^\u3000]+)\u3000{2}(\\{x:[^\u3000]+)\u3000{2}(\\{x:[^\u3000]+)")
TIME_LABEL = "\u3000\u3000\u3000{x:56}hours{x:95}\u3000\u3000{x:133}minutes{x:191}\u3000\u3000{x:230}seconds"
CENTRE_RE = re.compile(r"\{c:(\d+)\}")
SPACE = b"\x81\x40"


def load_script(script_dir=extract.SCRIPT_DIR):
    return [e for p in sorted(script_dir.glob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))]


def load_boxes():
    """docs/boxes.tsv -> {key: (px, lines)}."""
    rows = [line.split("\t") for line in BOXES.read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]
    return {r[0]: (int(r[2]), int(r[4])) for r in rows}


def box_of(entry, boxes):
    """(key, px, lines): the string's own row if it has one, else its group's."""
    own = f"{entry['group']}:{int(entry['off'], 16):x}"
    key = own if own in boxes else entry["group"]
    if key not in boxes:
        raise ValueError(f"{entry['id']}: no box for {own} in {BOXES.name}")
    return key, *boxes[key]


def fill(px):
    """Digits exactly px wide, the last 3 px a "|" (8 is 8 px wide, 4 is 9)."""
    n, nines = divmod(px - 3, 8)
    if n >= nines:
        return "8" * (n - nines) + "4" * nines + "|"
    return "8" * n + f"{{x:{px - 3}}}|"


def line_width(line, widths):
    """Pixels from the string's x to the pen after the line; a {x:NN} moves the pen."""
    x = 0
    for part in re.split(r"(\{x:\d+\})", line):
        m = PEN_RE.fullmatch(part)
        x = int(m[1]) if m else x + sum(widths[ord(c) - 0x20] if " " <= c <= "~" else 18 for c in part)
    return x


def centre(text, widths):
    """Resolve a leading {c:NN} on each line (centre the line in NN px) to a pen position."""
    lines = []
    for line in text.split("\n"):
        m = CENTRE_RE.match(line)
        if m:
            line = line[m.end():]
            pad = (int(m[1]) - line_width(line, widths)) // 2
            if pad < 0:
                raise ValueError(f"wider than its {m[1]} px: {line!r}")
            line = f"{{x:{pad}}}" * (pad > 0) + line
        lines.append(line)
    return "\n".join(lines)


def encode(text, tbl, widths):
    """English -> engine bytes (no terminator)."""
    text = centre(text, widths)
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


def encode_time(entry, text, tbl, widths, ref):
    """The playtime label: the game writes digits at fixed bytes, too close together for English words, so each word is
    a bank reference (ref(raw) -> 3 bytes) padded to its gap. Every word must start with {x:NN}: the padding moves the
    pen."""
    m = TIME_RE.fullmatch(text)
    if not m:
        raise ValueError(f"{entry['id']}: want 3 fullwidth spaces, {{x:NN}}word, 2, {{x:NN}}word, 2, {{x:NN}}word")
    hours, minutes, seconds = (ref(encode(t, tbl, widths)) for t in m.groups())
    return SPACE * 3 + hours.rjust(6) + SPACE * 2 + minutes.rjust(4) + SPACE * 2 + seconds


def check_pokes(entry, raw):
    """Cells the game overwrites with digits must stay blank fullwidth cells at the same byte offsets."""
    offs = {"save_title": TITLE_DIGITS, "time_label": TIME_DIGITS}.get(entry["group"], ())
    for off in offs:
        if raw[off:off + 2] != SPACE:
            raise ValueError(f"{entry['id']}: byte {off:#x} must be a fullwidth space (runtime digit)")


class Bank:
    """Long strings, in the unused tails of the commentary slots (77 B each, English fills about half). Offsets from
    BANK are 14-bit, both bytes with bit 7 set so they are never NUL."""

    def __init__(self, exe, free, orig=None, log=None):
        self.exe, self.free, self.seen, self.used = exe, free, {}, 0  # free: [[file offset, size]]
        self.orig, self.log = orig, log

    def ref(self, raw, writer="bank"):
        if raw not in self.seen:
            need = len(raw) + 1
            fits = [f for f in self.free if f[1] >= need]
            if not fits:
                sys.exit(f"string bank full: no gap of {need} B left for {raw!r}")
            gap = min(fits, key=lambda f: f[1])
            if self.log is not None:
                self.log.append((gap[0], bytes(self.orig[gap[0]:gap[0] + need]), raw + b"\0", writer))
            self.exe[gap[0]:gap[0] + need] = raw + b"\0"
            self.seen[raw] = gap[0] - BANK
            gap[0], gap[1] = gap[0] + need, gap[1] - need
            self.used += need
        off = self.seen[raw]
        assert 0 <= off < 0x4000
        return bytes((1, 0x80 | off >> 7, 0x80 | off & 0x7F))


def assemble(exe, map_bin, race_bin, widths, tmp):
    """Run armips over copies of the EXE, MAP.BIN and RACE.BIN; return the patched bytes of each and the race block's code."""
    tmp.mkdir(parents=True, exist_ok=True)
    names = [("EXE_OUT", tmp / "hook.exe"), ("MAP_OUT", tmp / "hook_map.bin"), ("RACE_BIN_OUT", tmp / "hook_race.bin"),
             ("RACE_OUT", tmp / "race_subs.bin"), ("WIDTHS_BIN", tmp / "widths.bin")]
    for (_, path), data in zip(names, (exe, map_bin, race_bin, b"", bytes(widths))):
        path.write_bytes(data)
    cmd = [str(ROOT / "tools/armips/armips.exe" if sys.platform == "win32" else ROOT / "tools/armips/armips"),
           str(ASM), "-erroronwarning"]
    for name, path in names:
        cmd += ["-strequ", name, path.resolve().as_posix()]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"armips failed:\n{r.stdout}{r.stderr}")
    return tuple(path.read_bytes() for _, path in names[:4])


def patched_files(texts, tmp, disc=extract.DISC_ORIG, writes=None):
    """texts: {id: English}. Return ({relative path: new bytes}, bank bytes used).

    If writes is a dict, append (file_off, orig_bytes, new_bytes, writer) tuples per modified binary file.
    """
    tbl = Table.load(extract.TBL_PATH)
    entries = {e["id"]: e for e in load_script()}
    orig_files = {rel: (disc / rel).read_bytes() for rel in (extract.EXE_REL, extract.MAP_REL)}
    exe_orig = orig_files[extract.EXE_REL]
    for ram, want in HOOK_ORIG.items():
        foff = ram - extract.EXE_BASE + extract.EXE_HDR
        got = exe_orig[foff:foff + len(want)]
        assert got == want, f"SLPS_011.69 hook site {ram:#x} (file {foff:#x}): expected {want.hex()}, got {got.hex()}"
    race_bin = (disc / RACE_REL).read_bytes()
    for rel, data, hooks in ((extract.MAP_REL, orig_files[extract.MAP_REL], MAP_HOOK_ORIG), (RACE_REL, race_bin, RACE_HOOK_ORIG)):
        for ram, want in hooks.items():
            got = data[ram - extract.OV_BASE:][:4]
            assert got == want, f"{rel} hook site {ram:#x}: expected {want.hex()}, got {got.hex()}"
    files = {rel: bytearray(data) for rel, data in orig_files.items()}
    def put(rel, off, data, writer):
        if writes is not None:
            writes.setdefault(rel, []).append((off, orig_files[rel][off:off + len(data)], bytes(data), writer))
        files[rel][off:off + len(data)] = data
    widths, pix = font.load()
    encoded, times = {}, []
    for sid, text in texts.items():
        e = entries[sid]
        if e["status"] == "data":
            raise ValueError(f"{sid} is data, not text")
        raw = encode_bios(e, text) if e["group"] in BIOS_GROUPS else encode(text, tbl, widths)
        if e["group"] == "time_label":
            times.append(sid)  # needs the bank, which needs every other length first
            continue
        check_pokes(e, raw)
        if len(raw) >= e["slot_len"] and e["group"] in BIOS_GROUPS | IN_SLOT:
            raise ValueError(f"{sid}: {len(raw)} B does not fit its {e['slot_len']} B slot")
        encoded[sid] = raw

    free = []
    for sid, raw in encoded.items():
        if entries[sid]["group"] == "commentary":
            off, slot = int(entries[sid]["off"], 16), entries[sid]["slot_len"]
            kept = len(raw) + 1 if len(raw) < slot else 4  # a 3-byte reference and its NUL
            free.append([off + kept, slot - kept])
    bank_log = writes.setdefault(extract.EXE_REL, []) if writes is not None else None
    bank = Bank(files[extract.EXE_REL], free, exe_orig, bank_log)
    for sid, raw in sorted(encoded.items(), key=lambda kv: -len(kv[1])):  # longest first, while gaps are whole
        e = entries[sid]
        off, slot = int(e["off"], 16), e["slot_len"]
        if len(raw) >= slot:
            raw = bank.ref(raw, f"bank:{sid}")
        end = len(raw) + 1 if e["group"] == "commentary" else slot  # the tail of a commentary slot is the bank's
        put(e["file"], off, raw.ljust(end, b"\0"), sid)
    for sid in times:
        e = entries[sid]
        raw = encode_time(e, texts[sid], tbl, widths, lambda r, s=sid: bank.ref(r, f"bank:{s}"))
        check_pokes(e, raw)
        off, slot = int(e["off"], 16), e["slot_len"]
        assert len(raw) < slot
        put(e["file"], off, raw.ljust(slot, b"\0"), sid)

    files[extract.EXE_REL], files[extract.MAP_REL], files[RACE_REL], race_code = assemble(
        bytes(files[extract.EXE_REL]), bytes(files[extract.MAP_REL]), race_bin, widths, tmp)
    dummy = bytearray(subs.build((disc / subs.DUMMY_REL).stat().st_size, disc=disc))
    for tsv, off, size in race_subs.BLOCKS:
        data = race_subs.block(race_code, subs.load(tsv), radio.Radio(disc), widths, pix, size)
        dummy[off:off + size] = data.ljust(size, b"\0")
    files[subs.DUMMY_REL] = bytes(dummy)

    atlas = (disc / FONT_AMI).read_bytes()[FONT_OFF:FONT_OFF + 0x8000]
    new_atlas, copies = font.patch_atlas(atlas, pix), 0
    files.update(gfx.patched(disc))
    for ami in sorted(disc.rglob("*.AMI")):
        rel = ami.relative_to(disc).as_posix()
        data = files.get(rel) or ami.read_bytes()
        n = data.count(atlas)
        if n:
            files[rel] = data.replace(atlas, new_atlas)
            copies += n
    assert copies == FONT_COPIES, f"patched {copies} font copies, expected {FONT_COPIES}"
    assert struct.unpack_from("<I", atlas)[0]  # not a blank region
    for rel, data in files.items():
        assert len(data) == (disc / rel).stat().st_size, f"{rel} changed size"
    return {rel: bytes(data) for rel, data in files.items()}, bank.used


def marker_texts(ruler=False):
    """Every string replaced by its file offset plus filler (or, with ruler, digits that exactly fill its box)."""
    out, boxes = {}, load_boxes()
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
            text = TIME_LABEL
        elif ruler:
            _, px, lines = box_of(e, boxes)
            # commentary slots hold the bank in their tails: rule only the end of the line there
            text = "\n".join([f"{{x:{px - 48}}}44444|" if e["group"] == "commentary" else fill(px)] * lines)
        else:
            text = f"[{tag}] The quick brown fox jumps over the lazy dog"
            text = text[:room] if room >= len(tag) + 2 else tag[:room]
        out[e["id"]] = text
    return out


def script_texts():
    return {e["id"]: e["en"] for e in load_script() if e["en"] and e["status"] != "data"}
