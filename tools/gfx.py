"""gfx.py: redraw the Japanese lettering in the game's TIM pictures in English, at build time.

    python -X utf8 tools/gfx.py [D/S/SH.AMI ..] [--only 0-30] [--out DIR] [--zoom 2] [--cols 4]
        original beside English, one sheet per archive (default: every archive that changes) in work/gfx/

patched(disc) returns {archive: new bytes} for tools/insert.py. What is drawn where: gfx/plan.py; names: gfx/names.py.
Pictures are drawn straight into the palette the original picture uses, so no palette or size ever changes.
"""
import argparse
import functools
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "gfx")]
sys.path.append(str(ROOT / "tools"))
import tim  # noqa: E402

FONT = ROOT / "fonts" / "Fredoka.ttf"
WHITE, BLACK = (255, 255, 255), (0, 0, 0)


@functools.lru_cache(None)
def font(size, weight, width):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([weight, width])
    return f


def fit(text, size, weight, room, min_size, max_width=100):
    """The largest font whose text is at most room px wide: condense first (down to 75%), then shrink."""
    for s in range(size, min_size - 1, -1):
        for width in range(max_width, 74, -5):
            f = font(s, weight, width)
            if f.getlength(text) <= room:
                return f
    raise ValueError(f"{text!r} does not fit {room} px at {min_size} px")


class Pic:
    """One picture: palette indices plus its RGB, with drawing that stays inside the colours the picture already uses."""

    def __init__(self, idx, tim_):
        self.idx, self.pal = idx.copy(), tim_.cluts[0].astype(float)
        self.h, self.w = idx.shape
        self.clear = tim_.stp[0] == 0  # transparent entries
        used = np.unique(idx)
        self.opaque = np.array([i for i in used if not self.clear[i]])
        self.empty = next((int(i) for i in used if self.clear[i]), None)

    @property
    def rgb(self):
        return self.pal[self.idx]

    def nearest(self, rgb):
        """Palette index (of the used, opaque ones) for each row of an (n, 3) array."""
        d = ((rgb[:, None, :] - self.pal[self.opaque][None]) ** 2 * (2, 4, 3)).sum(2)
        return self.opaque[d.argmin(1)]

    def common(self, box):
        x0, y0, x1, y1 = box
        v, n = np.unique(self.idx[y0:y1, x0:x1], return_counts=True)
        return int(v[n.argmax()])

    def ink(self, share=0.04):
        """The lettering's colour: the brightest colour that covers a fair share of the drawn pixels."""
        v, n = np.unique(self.idx, return_counts=True)
        keep = [(self.pal[i].sum(), i) for i, k in zip(v, n) if not self.clear[i] and k >= share * n[~self.clear[v]].sum()]
        return tuple(self.pal[max(keep)[1]])

    def erase(self, box, index=None):
        """Flat background: fill with index (default: the box's most common one)."""
        x0, y0, x1, y1 = box
        self.idx[y0:y1, x0:x1] = self.common(box) if index is None else index

    def quad(self, top, bottom):
        """Mask between two edges, each ((x, y), (x, y)): the face of a slanted sign."""
        im = Image.new("1", (self.w, self.h))
        ImageDraw.Draw(im).polygon([*top, *reversed(bottom)], fill=1)
        return np.asarray(im).copy()

    def erase_ink(self, box, is_ink, grow=1, region=None):
        """Textured background: replace the pixels is_ink(rgb) picks (and grow px around) by the nearest clean pixel of
        the same row, blended from both sides. region: (h, w) mask to stay in and take clean pixels from."""
        x0, y0, x1, y1 = box
        area = self.rgb[y0:y1, x0:x1]
        bad = is_ink(area)
        inside = np.ones_like(bad) if region is None else region[y0:y1, x0:x1]
        bad &= inside
        for _ in range(grow):
            p = np.pad(bad, 1)
            bad = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        bad &= inside
        out = area.copy()
        for y in range(y1 - y0):
            good = np.flatnonzero(~bad[y] & inside[y])
            if not len(good):  # a row that is all ink: take the row above
                out[y] = out[y - 1] if y else area[y]
                continue
            for x in np.flatnonzero(bad[y]):
                left, right = good[good < x], good[good > x]
                near = [g[k] for g, k in ((left, -1), (right, 0)) if len(g)]
                out[y, x] = area[y, near[(x + y) % len(near)]]
        self.idx[y0:y1, x0:x1][bad] = self.nearest(out[bad])

    def text(self, box, text, fill, size, align="c", outline=(), shadow=None, weight=600, min_size=7, slope=0.0,
             baseline=None, dy=0, keep=None, solid=False, max_width=100, clip=False):
        """Draw one line, its capitals centred in box. fill: a colour, or (top, bottom) for a gradient. outline:
        [(colour, px)] from the inside out. shadow: (colour, dx, dy). slope: px down per px right. keep: a (h, w) mask of
        pixels that must not change. solid: no blending on a transparent background. clip: cut the text at the box."""
        x0, y0, x1, y1 = box
        edge = max((r for _, r in outline), default=0)
        f = fit(text, size, weight, x1 - x0 - 2 * edge - (abs(shadow[1]) if shadow else 0), min_size, max_width)
        length = f.getlength(text)
        x = {"l": x0 + edge, "c": (x0 + x1 - length) / 2, "r": x1 - edge - length}[align]
        cap = -f.getbbox("H", anchor="ls")[1]
        base = baseline if baseline is not None else round((y0 + y1 + cap) / 2) + dy
        x = round(x)

        def mask(stroke, ox=0, oy=0):
            im = Image.new("L", (self.w + 80, self.h + 80))
            ImageDraw.Draw(im).text((x + ox + 40, base + oy + 40), text, font=f, fill=255, anchor="ls", stroke_width=stroke)
            if slope:
                cx = (x0 + x1) / 2 + 40
                im = im.transform(im.size, Image.AFFINE, (1, 0, 0, -slope, 1, slope * cx), Image.BICUBIC)
            a = np.asarray(im, float) / 255
            inside = a[40:-40, 40:-40]
            if a.sum() - inside.sum() > 1.5 and not clip:
                raise ValueError(f"{text!r} runs out of its {self.w}x{self.h} picture")
            return inside

        layers = []
        if shadow:
            layers.append((shadow[0], mask(edge, shadow[1], shadow[2])))
        layers += [(colour, mask(r)) for colour, r in reversed(list(outline))]
        layers.append((fill, mask(0)))

        cover = np.zeros((self.h, self.w))
        canvas = self.rgb.copy()
        was_clear = self.clear[self.idx]
        canvas[was_clear] = 0
        for colour, a in layers:
            if isinstance(colour[0], (tuple, list, np.ndarray)):  # gradient over the capitals' height
                t = np.clip((np.arange(self.h) - (base - cap)) / max(1, cap), 0, 1)[:, None]
                colour = (np.array(colour[0], float) * (1 - t) + np.array(colour[1], float) * t)[:, None, :]
            else:
                colour = np.array(colour, float)
            if outline or solid:  # hard edge on a transparent background: no black fringe
                first = was_clear & (cover < 0.5) & (a > 0)
                canvas = np.where(first[..., None], colour, canvas * (1 - a[..., None]) + colour * a[..., None])
            else:
                canvas = canvas * (1 - a[..., None]) + colour * a[..., None]
            cover = 1 - (1 - cover) * (1 - a)
        change = cover > 0.06
        change &= ~was_clear | (cover > (0.45 if outline or solid else 0.2))
        if keep is not None:
            change &= ~keep
        if clip:
            inside = np.zeros_like(change)
            inside[max(0, y0):y1, x0:x1] = True
            change &= inside
        self.idx[change] = self.nearest(canvas[change])


def redraw(data, plan):
    """data: bytearray of one archive, changed in place. plan: {picture number: function(Pic)}."""
    found, done, errors = tim.scan(data), {}, []
    for n, draw in plan.items():
        t = found[n]
        key = (id(draw), bytes(data[t.off:t.end]))  # BARN01.AMI holds eleven copies of the same pictures
        if key not in done:
            p = Pic(tim.indices(data, t), t)
            try:
                draw(p)
            except ValueError as e:
                errors.append(f"#{n}: {e}")
            done[key] = tim.pack(p.idx, t.bpp)
        data[t.pix:t.pix + t.size] = done[key]
    if errors:
        raise ValueError("\n".join(errors))


@functools.lru_cache(None)
def plans(disc):
    import plan
    return plan.plan(disc)


def _patch(disc, ami):
    data = bytearray((disc / ami).read_bytes())
    try:
        redraw(data, plans(disc)[ami])
    except ValueError as e:
        return ami, None, f"{ami}\n{e}"
    return ami, bytes(data), None


def patched(disc=tim.DISC, only=None):
    names = [ami for ami in plans(disc) if only is None or ami in only]
    if len(names) < 3:
        done = [_patch(disc, ami) for ami in names]
    else:
        with ProcessPoolExecutor(min(8, len(names))) as pool:
            done = list(pool.map(_patch, [disc] * len(names), names))
    errors = [e for _, _, e in done if e]
    if errors:
        raise ValueError("\n".join(errors))
    return {ami: data for ami, data, _ in done}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ami", nargs="*")
    ap.add_argument("--only", type=tim.ranges)
    ap.add_argument("--zoom", type=int, default=2)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--no-original", action="store_true")
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "gfx")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for ami, new in patched(only=args.ami or None).items():
        old = (tim.DISC / ami).read_bytes()
        found, ims = tim.scan(old), []
        for n in sorted(plans(tim.DISC)[ami]):
            if n in args.only if args.only else ami != "D/MAP/BARN01.AMI" or n < 150:  # eleven equal blocks
                a, b = tim.image(old, found[n]), tim.image(new, found[n])
                ims += [(f"#{n} EN", b)] if args.no_original else [(f"#{n} JP", a), (f"#{n} EN", b)]
        if ims:
            path = args.out / (ami.replace("/", "_") + ".png")
            tim.sheet(ims, args.cols, args.zoom).save(path)
            print(path)


if __name__ == "__main__":
    main()
