"""font.py: the English VWF font.

    python -X utf8 tools/font.py TTF      re-render fonts/ascii.png from Varela Round (docs/fonts.md)

fonts/ascii.png is the source the build reads: 16x6 cells of 16x16 for ASCII 0x20-0x7F, grey level = brightness,
only the left/top 15 px of a cell are drawn. Red pixel in a cell's last row = its advance width (x = width).
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT / "fonts" / "ascii.png"
RED = (255, 0, 0)
SIZE, BASELINE = 12, 12


def render(ttf):
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype(ttf, SIZE)
    sheet = Image.new("RGB", (256, 96))
    for i in range(96):
        ch = chr(0x20 + i)
        cell = Image.new("L", (16, 16))
        draw = ImageDraw.Draw(cell)
        width = 4
        if 0x20 < ord(ch) < 0x7F:
            left, top, right, bottom = font.getbbox(ch, anchor="ls")
            draw.text((max(0, -left), BASELINE), ch, font=font, fill=255, anchor="ls")
            width = max(round(font.getlength(ch)), cell.getbbox()[2] + 1)
            assert cell.getbbox()[2] <= 15 and cell.getbbox()[3] <= 15, f"{ch!r} does not fit its cell"
        # The TTF is a little faint at this size: lift the mid tones.
        cell = cell.point(lambda v: round(255 * (v / 255) ** 0.8))
        rgb = Image.merge("RGB", (cell, cell, cell))
        rgb.putpixel((width, 15), RED)
        sheet.paste(rgb, (i % 16 * 16, i // 16 * 16))
    SHEET.parent.mkdir(exist_ok=True)
    sheet.save(SHEET)


def load():
    """Return (96 advance widths, 256x96 list of 4bpp palette indices)."""
    sheet = Image.open(SHEET).convert("RGB")
    widths, pix = [], [15] * (256 * 96)
    for i in range(96):
        ox, oy = i % 16 * 16, i // 16 * 16
        marks = [x for x in range(16) if sheet.getpixel((ox + x, oy + 15)) == RED]
        assert len(marks) == 1, f"cell {i:#x}: need one red width mark, found {len(marks)}"
        widths.append(marks[0])
        for y in range(15):
            for x in range(15):
                level = round(sheet.getpixel((ox + x, oy + y))[0] * 15 / 255)
                # Index 15 is transparent, 1-14 run dark to light, 0 is white.
                pix[(oy + y) * 256 + ox + x] = {0: 15, 15: 0}.get(level, level)
    return widths, pix


def patch_atlas(pixels, pix):
    """Overwrite the hiragana rows of the game's 256x256 4bpp atlas with the ASCII cells."""
    out = bytearray(pixels)
    for i in range(0, len(pix), 2):
        out[i // 2] = pix[i] | pix[i + 1] << 4
    return bytes(out)


def width(text, widths):
    """Pixel width of one line of plain ASCII."""
    return sum(widths[ord(c) - 0x20] for c in text)


if __name__ == "__main__":
    render(sys.argv[1])
