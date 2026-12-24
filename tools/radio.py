"""radio.py: the barn radio's programmes (MAP.BIN bytecode, docs/re/radio.md) and the voice clips they play.

    python -X utf8 tools/radio.py                 # every programme: its steps
    python -X utf8 tools/radio.py --clips         # each voice clip once: voice number, file, channel, seconds, programmes
    python -X utf8 tools/radio.py --wav work/radio # the clips as 16 kHz mono WAV (ffmpeg), for transcription
"""
import argparse
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DISC = ROOT / "work" / "disc_orig"
EXE_BASE, MAP_BASE = 0x8000F800, 0x800C4980
OFFSETS = 0x800DD402  # u16 per programme: byte offset of its u32 steps in D/E/BRI.AMI (loaded at 0x800a2b10)
OPS, FIRST_OP, N_OPS = 0x800C49EC, 0x78, 0x2A  # handler per opcode
OP_SHIFT, VOICE_SHIFT = 0x800DCB60, 0x800DD15C
VOICE_OP = 0x800C60B8  # handler: play voice
REMAP = 0x8008CF6E  # s16 per voice number: clip = file * 32 + channel + 1
SECTOR, SAMPLES, RATE = 2336, 4032, 18900
SYNC = b"\x00" + b"\xff" * 10 + b"\x00" + bytes([0, 2, 0, 2])


class Radio:
    def __init__(self, disc=DISC):
        self.disc = disc
        self.exe = (disc / "SLPS_011.69").read_bytes()
        self.map = (disc / "D/BIN/MAP.BIN").read_bytes()
        self.bri = (disc / "D/E/BRI.AMI").read_bytes()
        self.op_shift = self.word(OP_SHIFT, "<h")
        self.voice_shift = self.word(VOICE_SHIFT, "<h")

    def word(self, a, fmt="<I"):
        data, base = (self.map, MAP_BASE) if a >= MAP_BASE else (self.exe, EXE_BASE)
        return struct.unpack_from(fmt, data, a - base)[0]

    def steps(self, prog):
        """[(handler address, word, opcode)] up to the step that ends the programme (FIRST_OP)."""
        a, out = self.word(OFFSETS + 2 * prog, "<H"), []
        while a + 4 * len(out) + 4 <= len(self.bri):
            w = struct.unpack_from("<I", self.bri, a + 4 * len(out))[0]
            op = (w >> self.op_shift & 0x1FF) - FIRST_OP
            if not 0 <= op < N_OPS:
                break
            out.append((self.word(OPS + 4 * op), w, op + FIRST_OP))
            if op == 0:
                break
        return out

    def voices(self, prog):
        return [w >> self.voice_shift & 0xFFFF for h, w, _ in self.steps(prog) if h == VOICE_OP]

    def clip(self, voice):
        """(file number, channel) of a voice number."""
        return divmod(self.word(REMAP + 2 * voice, "<h") - 1, 32)

    def sectors(self, voice):
        """The clip's audio sectors, in play order: [(sector number in the file, 2336 bytes)]."""
        f, ch = self.clip(voice)
        b = (self.disc / f"D/AVOI/V{f:03d}.STR").read_bytes()
        return [(o // SECTOR, b[o:o + SECTOR]) for o in range(0, len(b), SECTOR) if b[o + 2] & 4 and b[o + 1] == ch]


def race_voices(disc=DISC):
    """Voice numbers of the race commentary: RACE.BIN's tables, read by its dispatcher 0x800d951c, and one fixed clip."""
    race = (disc / "D/BIN/RACE.BIN").read_bytes()
    a, b = 0x800E6794 - MAP_BASE, 0x800E7908 - MAP_BASE
    found = {v for v, in struct.iter_unpack("<h", race[a:b])} | {0x1869}
    return sorted(v for v in found if 0 < v < (0x80090532 - REMAP) // 2 and v != 0xFF)


def select_voices(disc=DISC):
    """Voice numbers of the pig select screen: its table of slogans, 1 = no pig there, and the prompt after them."""
    exe = (disc / "SLPS_011.69").read_bytes()
    return sorted({v for v in struct.unpack_from("<14i", exe, 0x80096AE0 - EXE_BASE) if v != 1} | {0x7FE})


def wav(sectors, path, rate=16000):
    with tempfile.NamedTemporaryFile(suffix=".str", delete=False) as t:
        t.write(b"".join(SYNC + s for _, s in sectors))
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "psxstr", "-i", t.name, "-vn", "-ac", "1", "-ar", str(rate),
                        str(path)], check=True)
    finally:
        Path(t.name).unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--programmes", type=int, default=0x7A, help="how many ids to read")
    ap.add_argument("--clips", action="store_true")
    ap.add_argument("--wav", type=Path)
    args = ap.parse_args()
    r = Radio()
    used = {}
    for p in range(1, args.programmes):
        steps = r.steps(p)
        if not (args.clips or args.wav):
            print(f"{p:#04x}", " ".join(f"v{w >> r.voice_shift & 0xFFFF:04x}" if h == VOICE_OP else f"{op:02x}"
                                        for h, w, op in steps))
        for v in r.voices(p):
            used.setdefault(v, []).append(p)
    if args.clips or args.wav:
        total = 0
        for v, progs in sorted(used.items()):
            f, ch = r.clip(v)
            s = r.sectors(v)
            total += len(s) * SAMPLES / RATE
            print(f"v{v:04x}\tV{f:03d}\tc{ch}\t{len(s) * SAMPLES / RATE:.1f}\t{','.join(f'{p:x}' for p in progs)}")
            if args.wav:
                args.wav.mkdir(parents=True, exist_ok=True)
                wav(s, args.wav / f"v{v:04x}.wav")
        print(f"# {len(used)} clips, {total / 60:.1f} min")


if __name__ == "__main__":
    main()
