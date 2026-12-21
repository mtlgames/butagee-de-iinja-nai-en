"""Warp to scenes on one or more builds in parallel and put every shot on one sheet.

    python -X utf8 tools/debug/shots.py SHEET.png CUE[,CUE...] SCENE[:ROUTE]... [--frames N] [--shots a,b] [--lua F]...
ROUTE = steps pressed after the scene is up, "FRAMES BUTTONS;..." with _ for spaces: shop:8_right;40_-
Runs land in work/qa/<sheet name>/<cue>_<n>_<scene>/. Exit 1 if any run failed or ended on one flat colour.
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

FRAMES = dict(line.split("\t")[::2] for line in
              (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines() if line[:1] != "#")

ap = argparse.ArgumentParser()
ap.add_argument("sheet", type=Path)
ap.add_argument("cues")
ap.add_argument("scenes", nargs="+")
ap.add_argument("--frames", type=int, default=0, help="extra frames after the scene's own")
ap.add_argument("--shots", help="absolute frames to shoot besides the final one")
ap.add_argument("--lua", action="append", default=[])
ap.add_argument("--var", action="append", default=[])
ap.add_argument("--sav", help="memory card (.mcd)")
ap.add_argument("--cols", type=int, default=4)
ap.add_argument("--zoom", type=int, default=2)
args = ap.parse_args()


def run(job):
    cue, i, spec = job
    scene, _, route = spec.partition(":")
    steps = route.replace("_", " ")
    out = ROOT / "work/qa" / args.sheet.stem / f"{Path(cue).stem}_{i:02d}_{scene}"
    total = int(FRAMES[scene]) + args.frames + sum(int(s.split()[0]) for s in steps.split(";") if s)
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), cue, "--out", str(out), "--smoke",
           "--script", "tools/debug/warp.lua", "--var", f"SCENE='{scene}'", "--frames", str(total)]
    if steps:
        cmd += ["--var", f"AFTER='{steps}'", "--var", f"AFTER_AT={FRAMES[scene]}"]
    if args.shots:
        cmd += ["--shots", args.shots]
    if args.sav:
        cmd += ["--sav", args.sav]
    for lua in args.lua:
        cmd += ["--script", lua]
    for var in args.var:
        cmd += ["--var", var]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, out, r.stdout.strip().splitlines()[-1:]


jobs = [(cue, i, s) for cue in args.cues.split(",") for i, s in enumerate(args.scenes)]
with ThreadPoolExecutor(8) as pool:
    results = list(pool.map(run, jobs))
images = []
for rc, out, last in results:
    print(rc, out.name, *last)
    images += [p for p in (sorted(out.glob("f0*.png")) if args.shots else []) + [out / "final.png"] if p.exists()]
w, h = 320 * args.zoom, 240 * args.zoom
sheet = Image.new("RGB", (w * args.cols, h * -(-len(images) // args.cols)))
for i, p in enumerate(images):
    sheet.paste(Image.open(p).convert("RGB").resize((w, h), 0), (i % args.cols * w, i // args.cols * h))
args.sheet.parent.mkdir(parents=True, exist_ok=True)
sheet.save(args.sheet)
sys.exit(any(rc for rc, *_ in results))
