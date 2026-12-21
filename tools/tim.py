"""tim.py: PS1 TIMs inside the game's .AMI archives (back to back, uncompressed): list, decode, write pixels back.

    python -X utf8 tools/tim.py D/S/SH.AMI [--only 0-30,90] [--cols 4] [--zoom 1] [--out SHEET.png]
"""
import argparse
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DISC = ROOT / "work" / "disc_orig"


@dataclass
class Tim:
    off: int
    bpp: int
    pix: int  # file offset of the pixel data
    w: int
    h: int
    cluts: list  # palettes, each an (n, 3) uint8 array; a CLUT block is cut into rows of 16 or 256 colours
    stp: list  # raw 16-bit colours, same shape
    vram: tuple
    end: int

    @property
    def size(self):
        return self.w * self.h * self.bpp // 8


def parse(data, off):
    """The TIM at off, or None."""
    if off + 20 > len(data):
        return None
    tag, flag = struct.unpack_from("<II", data, off)
    if tag != 0x10 or flag not in (8, 9, 2):
        return None
    pos, cluts, raws = off + 8, [], []
    if flag & 8:
        n, _, _, cw, ch = struct.unpack_from("<IHHHH", data, pos)
        if n != 12 + cw * ch * 2 or pos + n > len(data):
            return None
        raw = np.frombuffer(data, "<u2", cw * ch, pos + 12)
        per = 16 if flag == 8 else 256
        for i in range(0, len(raw) - per + 1, per):
            c = raw[i:i + per].astype(np.uint32)
            cluts.append(np.stack([(c >> s & 31) * 255 // 31 for s in (0, 5, 10)], 1).astype(np.uint8))
            raws.append(raw[i:i + per])
        pos += n
    n, vx, vy, w, h = struct.unpack_from("<IHHHH", data, pos)
    if n < 12 + w * h * 2 or pos + n > len(data) or not w * h:
        return None
    bpp = {8: 4, 9: 8, 2: 16}[flag]
    return Tim(off, bpp, pos + 12, w * 16 // bpp, h, cluts, raws, (vx, vy), pos + n)


def scan(data):
    """Every TIM in the archive, in file order."""
    out, off = [], 4 if struct.unpack_from("<I", data)[0] != 0x10 else 0
    while off < len(data):
        t = parse(data, off)
        if t:
            out.append(t)
            off = t.end
        else:
            off = data.find(b"\x10\0\0\0", off + 1)
            if off < 0:
                break
    return out


def indices(data, t):
    """(h, w) array of palette indices."""
    raw = np.frombuffer(bytes(data[t.pix:t.pix + t.size]), np.uint8)
    if t.bpp == 4:
        raw = np.stack([raw & 15, raw >> 4], 1).reshape(-1)
    return raw.reshape(t.h, t.w).copy()


def pack(idx, bpp):
    flat = idx.reshape(-1).astype(np.uint8)
    return (flat[::2] | flat[1::2] << 4).tobytes() if bpp == 4 else flat.tobytes()


def image(data, t, clut=0):
    if t.bpp == 16:
        c = np.frombuffer(bytes(data[t.pix:t.pix + t.size]), "<u2").astype(np.uint32).reshape(t.h, t.w)
        return Image.fromarray(np.stack([(c >> s & 31) * 255 // 31 for s in (0, 5, 10)], 2).astype(np.uint8))
    return Image.fromarray(t.cluts[clut][indices(data, t)])


def sheet(images, cols, zoom):
    """[(label, image)] on one grid."""
    cw, ch = max(i.width for _, i in images) * zoom + 4, max(i.height for _, i in images) * zoom + 14
    out = Image.new("RGB", (cw * cols, ch * -(-len(images) // cols)), (70, 0, 90))
    draw = ImageDraw.Draw(out)
    for n, (label, im) in enumerate(images):
        x, y = n % cols * cw, n // cols * ch
        draw.text((x + 1, y), label, fill=(255, 255, 0))
        out.paste(im.resize((im.width * zoom, im.height * zoom), Image.NEAREST), (x, y + 12))
    return out


def ranges(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ami")
    ap.add_argument("--only", type=ranges)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--zoom", type=int, default=1)
    ap.add_argument("--clut", type=int, default=0)
    ap.add_argument("--disc", type=Path, default=DISC)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    data = (args.disc / args.ami).read_bytes()
    found = scan(data)
    if not args.out:
        for n, t in enumerate(found):
            print(f"#{n} {t.off:#x} {t.w}x{t.h} {t.bpp}bpp cluts={len(t.cluts)} vram={t.vram}")
        return
    pick = [n for n in args.only or range(len(found)) if n < len(found)]
    ims = [(f"#{n}", image(data, found[n], min(args.clut, max(0, len(found[n].cluts) - 1)))) for n in pick]
    sheet(ims, args.cols, args.zoom).save(args.out)


if __name__ == "__main__":
    sys.exit(main())
