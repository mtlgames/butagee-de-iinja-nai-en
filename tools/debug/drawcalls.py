"""Every static draw_text call: caller, x, y (offsets from the screen origin the game adds), slot, string id, Japanese.

    python -X utf8 tools/debug/drawcalls.py [id or group substring]
Registers are followed backwards from the jal inside one basic run of code, so a dynamic value prints as ?.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import insert  # noqa: E402

want = sys.argv[1] if len(sys.argv) > 1 else ""
strings = {(e["file"], int(e["ram"], 16)): e for e in insert.load_script()}
JAL = 3 << 26 | extract.DRAW_TEXT >> 2 & 0x3FFFFFF

for rel, base in ((extract.EXE_REL, extract.EXE_BASE - extract.EXE_HDR), (extract.MAP_REL, extract.OV_BASE)):
    data = (extract.DISC_ORIG / rel).read_bytes()
    word = lambda off: struct.unpack_from("<I", data, off)[0]
    for off in range(0, len(data) - 7, 4):
        if word(off) != JAL:
            continue
        reg, slot = {0: 0}, None  # reg -> constant, or ("+", n) = unknown base plus n
        for p in [*range(max(0, off - 40 * 4), off, 4), off + 4]:
            w = word(p)
            op, rs, rt, rd, imm = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w & 0xFFFF
            simm = imm - 0x10000 if imm & 0x8000 else imm
            if op == 3:
                reg = {0: 0}
            elif op == 15:
                reg[rt] = imm << 16
            elif op in (9, 13):
                src = reg.get(rs)
                val = imm if op == 13 else simm
                reg[rt] = ("+", src[1] + val) if isinstance(src, tuple) else None if src is None else src + val
            elif op == 35:
                reg[rt] = ("+", 0)
            elif op == 0 and w & 63 == 0x21:
                a, b = reg.get(rs), reg.get(rt)
                reg[rd] = a if rt == 0 else b if rs == 0 else None
            elif op == 0:
                reg[rd] = None
            elif op == 43 and rs == 29 and imm == 0x10:
                slot = reg.get(rt)
        show = lambda v: "?" if v is None else f"{v[1]}" if isinstance(v, tuple) else str(v)
        a0 = reg.get(4)
        e = strings.get((rel, a0)) if isinstance(a0, int) else None
        text = f"{e['id']} {e['group']} {e['jp']}" if e else "(dynamic)"
        line = f"{base + off:X}\tx={show(reg.get(5))}\ty={show(reg.get(6))}\tslot={show(slot)}\t{text}"
        if want in line:
            print(line)
