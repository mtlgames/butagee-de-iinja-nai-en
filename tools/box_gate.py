"""box_gate.py: width gate. Every text group has a measured box with a shot (the skill's boxes.py) and every English
line fits it in pixels.

    python -X utf8 tools/box_gate.py
BIOS groups are left out: the console's own memory card screen draws them, and insert.encode_bios fixes their length.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import font  # noqa: E402
import insert  # noqa: E402
from skill import SKILL  # noqa: E402


def overflows(entry, text, boxes, widths):
    """Problems of one English string against its box."""
    _, px, rows = insert.box_of(entry, boxes)
    lines = insert.centre(text, widths).split("\n")
    out = [f"{entry['id']}: {len(lines)} lines, box holds {rows}"] if len(lines) > rows else []
    return out + [f"{entry['id']}: {w} px, box is {px}: {line!r}" for line in lines
                  if (w := insert.line_width(line, widths)) > px]


def main():
    boxes, (widths, _) = insert.load_boxes(), font.load()
    rows, bad = [], []
    for e in insert.load_script():
        if e["status"] in ("data", "empty") or e["group"] in insert.BIOS_GROUPS:
            continue
        key = insert.box_of(e, boxes)[0]
        rows.append("\t".join((e["id"], key, e["jp"], e["en"].replace("\n", "\\n"))))
        if e["en"]:
            bad += overflows(e, e["en"], boxes, widths)
    text = ROOT / "work" / "text.tsv"
    text.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(*bad, sep="\n", end="\n" if bad else "")
    print(f"box_gate: {len(rows)} strings, {len(bad)} over their box")
    rc = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/boxes.py"), str(text),
                         str(insert.BOXES), "--root", str(ROOT)]).returncode
    return 1 if bad or rc else 0


if __name__ == "__main__":
    sys.exit(main())
