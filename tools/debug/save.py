#!/usr/bin/env python3
"""Edit a "Butagee" de Iinja Nai? PS1 memory card save (.mcd).

Starts from a real game-written base .mcd (e.g. work/saves/base.mcd), never zeros.
Updates fields inside the save struct (block + 0x200 == RAM 0x800c3070) and
recomputes the PS1 directory frame XOR byte (+0x7f).

Example:
    python -X utf8 tools/debug/save.py work/saves/base.mcd work/saves/rich.mcd --money 99999 --date 615 --turn 3
"""
import argparse
import struct
from pathlib import Path

BLOCK_SIZE = 0x2000
SAVE_STRUCT_OFF = 0x200  # offset inside the 8 KB block (== RAM 0x800c3070)

FIELDS = {
    "pig": (0x002, "<B"),
    "weight": (0x004, "<H"),
    "bone": (0x00a, "<H"),
    "guts": (0x00c, "<H"),
    "speed": (0x00e, "<H"),
    "stamina": (0x010, "<H"),
    "stamina_max": (0x012, "<H"),
    "date": (0x20E, "<H"),
    "turn": (0x211, "<B"),
    "hours": (0x214, "<B"),
    "minutes": (0x215, "<B"),
    "seconds": (0x216, "<B"),
    "money": (0x3F8, "<I"),
}


def fix_checksums(mcd: bytearray, slot: int) -> None:
    # 1. Game block checksum (0x8002fed4 / 0x8002ffa0): XOR of blk[0x000..0x6fd] as u16 LE at blk+0x6fe
    blk = slot * BLOCK_SIZE
    cx = 0
    for i in range(0x6FE):
        cx ^= mcd[blk + i]
    struct.pack_into("<H", mcd, blk + 0x6FE, cx)
    # 2. PS1 memory card directory frame XOR byte (+0x7f)
    off = slot * 0x80
    dx = 0
    for i in range(0x7F):
        dx ^= mcd[off + i]
    mcd[off + 0x7F] = dx


def inspect_slot(mcd: bytes, slot: int) -> dict:
    base = slot * BLOCK_SIZE + SAVE_STRUCT_OFF
    return {k: struct.unpack_from(fmt, mcd, base + rel)[0] for k, (rel, fmt) in FIELDS.items()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="game-written base .mcd")
    ap.add_argument("dst", nargs="?", help="output .mcd (omit to inspect only)")
    ap.add_argument("--slot", type=int, default=1, choices=range(1, 16), help="1-based memory card slot (default 1)")
    for name in FIELDS:
        ap.add_argument(f"--{name.replace('_', '-')}", type=int, default=None)
    args = ap.parse_args()

    mcd = bytearray(Path(args.src).read_bytes())
    if len(mcd) != 16 * BLOCK_SIZE:
        raise SystemExit(f"expected 131072-byte PS1 .mcd, got {len(mcd)}")
    if mcd[args.slot * 0x80] != 0x51:
        raise SystemExit(f"slot {args.slot} is not an in-use single-block save (state={mcd[args.slot*0x80]:#x})")

    base = args.slot * BLOCK_SIZE + SAVE_STRUCT_OFF
    changed = []
    for name, (rel, fmt) in FIELDS.items():
        val = getattr(args, name)
        if val is not None:
            struct.pack_into(fmt, mcd, base + rel, val)
            changed.append(f"{name}={val}")

    if not args.dst:
        print(inspect_slot(bytes(mcd), args.slot))
        return 0

    fix_checksums(mcd, args.slot)
    out = Path(args.dst)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(mcd)
    print(f"wrote {out} slot={args.slot}" + (f" ({', '.join(changed)})" if changed else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
