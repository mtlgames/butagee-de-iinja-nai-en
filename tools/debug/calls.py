"""RE helper across the EXE and all overlays: compact disassembly, and every `jal` with the code before it.

    python -X utf8 tools/debug/calls.py d exe|map|event|race|end ADDR COUNT
    python -X utf8 tools/debug/calls.py c BEFORE TARGET...     (all addresses hex)
"""
import struct
import sys

from capstone import CS_ARCH_MIPS, CS_MODE_LITTLE_ENDIAN, CS_MODE_MIPS32, Cs

MD = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 + CS_MODE_LITTLE_ENDIAN)
D = "work/disc_orig/"
FILES = {"exe": (D + "SLPS_011.69", 0x8000F800)}
FILES |= {k: (D + f"D/BIN/{v}.BIN", 0x800C4980)
          for k, v in dict(map="MAP", event="EVENT", race="RACE", end="END_G").items()}


def dis(data, base, addr, count):
    for a in range(addr, addr + count * 4, 4):
        raw = data[a - base:a - base + 4]
        ins = next(MD.disasm(raw, a), None)
        yield a, f"{ins.mnemonic} {ins.op_str}" if ins else ".word " + raw[::-1].hex()


def main():
    if sys.argv[1] == "d":
        path, base = FILES[sys.argv[2]]
        rows = dis(open(path, "rb").read(), base, int(sys.argv[3], 16), int(sys.argv[4]))
        print("; ".join(f"{a & 0xFFFFFF:06X} {s}" for a, s in rows))
        return
    before = int(sys.argv[2])
    for t in sys.argv[3:]:
        print("==", t)
        word = 3 << 26 | int(t, 16) >> 2 & 0x3FFFFFF
        for name, (path, base) in FILES.items():
            data = open(path, "rb").read()
            for off in range(0, len(data) - 3, 4):
                if struct.unpack_from("<I", data, off)[0] == word:
                    ctx = dis(data, base, base + off - 4 * before, before + 2)
                    print(name, f"{base + off:X}", " | ".join(s for _, s in ctx))


main()
