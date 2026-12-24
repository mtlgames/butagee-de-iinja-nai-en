#!/usr/bin/env python3
"""tour.py: resumable Phase 8 EN + JP reference QA tour, stress-save checks, and text coverage logger.

Built on $SKILL/scripts/pool.py (worker cap, timeout with tree kill, 1 retry, hash-keyed skip).

Usage:
    python -X utf8 tools/tour.py [--side en|jp|both] [--only NAME ...] [--jobs N] [--cover]
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / "scripts"))
import pool  # noqa: E402

EN_CUE = ROOT / "build" / "butagee_en.cue"
JP_CUE = ROOT / "rom" / "'Butagee' de Iinja Nai (Japan).cue"
EN_BIN = ROOT / "build" / "butagee_en.bin"
WARP = ROOT / "tools" / "debug" / "warp.lua"
STRVIEW = ROOT / "tools" / "debug" / "stringview.lua"
BASE_MCD = ROOT / "work" / "saves" / "base.mcd"

SCENES_FRAMES = {
    line.split("\t")[0]: int(line.split("\t")[2])
    for line in (ROOT / "tools" / "debug" / "scenes.tsv").read_text(encoding="utf-8").splitlines()
    if line and not line.startswith("#")
}

# Route helper strings (PS1 confirm = circle; spaces between duration and key).
VS_ENTER = "8 circle;200 -;8 circle;200 -;8 circle;200 -;8 circle;150 -;8 left;40 -;8 circle;300 -;8 cross;200 -;8 cross;200 -"
P_ADV = "8 circle;242 -;8 circle;242 -;8 circle;242 -;8 circle;242 -;8 circle;242 -;8 circle;242 -"
RACE_ROUTE = (
    "8 down;40 -;8 circle;100 -;8 left;40 -;8 circle;600 -;"
    "8 left;90 -;8 circle;600 -;8 circle;60 -;8 up;60 -;8 circle;60 -;"
    "8 cross;700 -;8 right;90 -;"
    f"{P_ADV};{P_ADV};{P_ADV};8 circle;242 -;1500 -;8 circle;500 -;8 circle;500 -;8 circle;400 -"
)

# Each case: dict(scene, route="", extra_frames=0, shots=None, sav=None, cols=2, zoom=2, desc="")
CASES = {
    # Front-end
    "title": dict(scene="title", extra_frames=200, shots="2600,2750", cols=2, zoom=2),
    # the pig's name shows only after confirm
    "pig_select": dict(scene="pig_select", route="8 circle;150 -", shots="2900,3100,3240", cols=2, zoom=2),
    "config": dict(
        scene="config",
        route="8 circle;150 -;8 down;20 -;8 down;20 -;8 circle;150 -",
        shots="3500,3650,3850",
        cols=3, zoom=1,
    ),
    "memcard_load": dict(
        scene="memcard_load", sav=BASE_MCD,
        route="8 circle;200 -;8 right;40 -;8 circle;200 -",
        shots="3500,3700,3950",
        cols=2, zoom=2,
    ),
    "memcard_save": dict(
        scene="memcard_save", sav=BASE_MCD,
        route="8 circle;200 -;8 left;40 -;8 circle;200 -",
        shots="5600,5800,6050",
        cols=2, zoom=2,
    ),
    # VS mode (with base.mcd)
    "vs_menu": dict(
        scene="vs_menu", sav=BASE_MCD,
        route="8 circle;200 -;8 circle;200 -;8 circle;200 -;8 circle;150 -;8 left;40 -;8 circle;300 -;8 cross;200 -;8 cross;200 -;8 circle;300 -;8 cross;200 -",
        shots="3500,3700,3900,4100,4350,4650,4900,5200,5450",
        cols=3, zoom=1,
    ),
    "vs_password": dict(
        scene="barn_system",
        route="8 down;30 -;8 down;30 -;8 down;30 -;8 circle;250 -",
        shots="5150",
        cols=1, zoom=2,
    ),
    # Barn & submenus
    "barn_main": dict(
        scene="barn",
        route="250 -;8 right;40 -;8 circle;300 -;8 cross;150 -;8 right;40 -;8 circle;300 -",
        shots="4200,4500,4800,5100,5400",
        cols=3, zoom=1,
    ),
    "info_calendar": dict(
        scene="barn",
        route="250 -;8 right;40 -;8 right;40 -;8 circle;200 -;8 circle;250 -;"
              + ";".join(["8 right;120 -"] * 11),
        shots=",".join(str(5000 + i * 128) for i in range(12)),
        cols=4, zoom=1,
    ),
    "info_record": dict(
        scene="barn",
        route="250 -;8 right;40 -;8 right;40 -;8 circle;200 -;8 down;40 -;8 circle;300 -",
        shots="5100",
        cols=1, zoom=2,
    ),
    "info_courses": dict(
        scene="barn",
        route="250 -;8 right;40 -;8 right;40 -;8 circle;200 -;8 down;40 -;8 down;40 -;8 circle;250 -;"
              + ";".join(["8 right;150 -"] * 5),
        shots=",".join(str(5090 + i * 158) for i in range(6)),
        cols=3, zoom=1,
    ),
    "info_won": dict(
        scene="barn",
        route="250 -;8 right;40 -;8 right;40 -;8 circle;200 -;8 down;40 -;8 down;40 -;8 down;40 -;8 circle;300 -;8 right;120 -",
        shots="5140,5260",
        cols=2, zoom=2,
    ),
    "barn_calendar": dict(
        scene="barn_calendar",
        route="8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -",
        shots="4600,4668,4736,4804,4872,4940,5008,5076,5144,5212,5280,5348",
        cols=4, zoom=1,
    ),
    "barn_feed": dict(
        scene="barn",
        route="250 -;8 right;40 -;8 down;40 -;8 circle;200 -;8 down;40 -;8 down;40 -;8 down;40 -;8 circle;200 -",
        shots="4500,4750,4900,5100",
        cols=2, zoom=2,
    ),
    "barn_train": dict(
        scene="barn",
        route="250 -;8 down;40 -;8 circle;250 -;8 down;40 -;8 circle;250 -",
        shots="4500,4780,5050",
        cols=2, zoom=2,
    ),
    "barn_radio": dict(
        scene="barn",
        route="250 -;8 right;40 -;8 right;40 -;8 down;40 -;8 circle;300 -",
        shots="4600,4850,4980",
        cols=2, zoom=2,
    ),
    "barn_system": dict(
        scene="barn_system",
        route="8 down;40 -;8 down;40 -;8 down;40 -",
        shots="4800,4860,4920,4980",
        cols=2, zoom=2,
    ),
    # Shop
    "shop": dict(
        scene="shop",
        route="100 -;8 circle;150 -;8 down;40 -;8 circle;150 -;8 right;60 -;8 circle;150 -",
        shots="4600,4800,5000,5200,5450",
        cols=3, zoom=1,
    ),
    # Race flow (select -> hub -> betting -> paddock -> race -> podium)
    "race_flow": dict(
        scene="race_select",
        route=RACE_ROUTE,
        shots="4600,5000,5420,6200,7100,7520,10000,12000,14300,14460,14540,14760",
        cols=4, zoom=1,
    ),
    # Betting hall clean shot (before pressing pair buttons)
    "betting_hall": dict(
        scene="race_select",
        route="8 down;40 -;8 circle;100 -;8 left;40 -;8 circle;600 -;8 left;90 -;8 circle;600 -",
        shots="5950",
        cols=1, zoom=2,
    ),
    # 9 Minigames (banners + stat sheets)
    **{
        f"minigame_{i}": dict(scene=f"minigame_{i}", extra_frames=400, shots="4600,4850,5000", cols=3, zoom=1)
        for i in range(9)
    },
    # Ending & credits sequence split into 3 readable 3x2 sheets (through The End + Save for VS Mode)
    "ending_1": dict(
        scene="ending",
        extra_frames=2400,
        shots="4800,5200,5600,6000,6400,6800",
        cols=3, zoom=1,
    ),
    "ending_2": dict(
        scene="ending",
        extra_frames=4800,
        shots="7200,7600,8000,8400,8800,9200",
        cols=3, zoom=1,
    ),
    "ending_3": dict(
        scene="ending",
        extra_frames=7400,
        shots="9600,10000,10400,10800,11200,11600",
        cols=3, zoom=1,
    ),
    # Stress saves (loaded cold via --sav, route from title > Load > slot 1 > Yes > Barn > Status)
    "stress_max": dict(
        sav_only=ROOT / "work" / "saves" / "stress_max.mcd",
        route="2600 -;8 start;90 -;8 right;30 -;8 circle;1800 -;8 circle;120 -;8 left;40 -;8 circle;1200 -;8 right;40 -;8 circle;300 -",
        frames=6600,
        shots="4600,5900,6350",
        cols=3, zoom=1,
    ),
    "stress_zero": dict(
        sav_only=ROOT / "work" / "saves" / "stress_zero.mcd",
        route="2600 -;8 start;90 -;8 right;30 -;8 circle;1800 -;8 circle;120 -;8 left;40 -;8 circle;1200 -;8 right;40 -;8 circle;300 -",
        frames=6600,
        shots="4600,5900,6350",
        cols=3, zoom=1,
    ),
    "stress_mid": dict(
        sav_only=ROOT / "work" / "saves" / "stress_mid.mcd",
        route="2600 -;8 start;90 -;8 right;30 -;8 circle;1800 -;8 circle;120 -;8 left;40 -;8 circle;1200 -;8 right;40 -;8 circle;300 -",
        frames=6600,
        shots="4600,5900,6350",
        cols=3, zoom=1,
    ),
}


def route_frames(route: str) -> int:
    return sum(int(s.split()[0]) for s in route.split(";") if s.strip())


def make_sheet(run_dir: Path, out_png: Path, cols: int, zoom: int) -> None:
    imgs = sorted(run_dir.glob("f0*.png"))
    final = run_dir / "final.png"
    if not imgs and final.exists():
        imgs = [final]
    if not imgs:
        return
    w, h = 320 * zoom, 240 * zoom
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), (0, 0, 0))
    for i, p in enumerate(imgs):
        im = Image.open(p).convert("RGB").resize((w, h), 0)
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)


def hash_key(name: str, side: str, cover: bool) -> str:
    h = hashlib.sha1()
    h.update(f"{name}|{side}|{cover}|{CASES[name]}".encode("utf-8"))
    if side == "en" and EN_BIN.exists():
        h.update(str(EN_BIN.stat().st_size).encode())
        h.update(str(int(EN_BIN.stat().st_mtime)).encode())
    h.update(WARP.read_bytes())
    return h.hexdigest()[:16]


def run_job(job, cover: bool):
    side, name = job
    cfg = CASES[name]
    cue = EN_CUE if side == "en" else JP_CUE
    base_dir = ROOT / "work" / "qa" / ("cover" if cover else ("tour" if side == "en" else "tour_jp"))
    run_dir = base_dir / "_runs" / name
    out_png = base_dir / f"{name}.png"
    if run_dir.exists():
        shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"),
        str(cue), "--out", str(run_dir), "--smoke",
        "--script", str(WARP),
    ]
    if "sav_only" in cfg:
        cmd += ["--sav", str(cfg["sav_only"]), "--route-str", cfg["route"], "--frames", str(cfg["frames"])]
    else:
        scene = cfg["scene"]
        base_f = SCENES_FRAMES[scene]
        route = cfg.get("route", "")
        total = base_f + cfg.get("extra_frames", 0) + route_frames(route)
        cmd += ["--var", f"SCENE='{scene}'", "--frames", str(total)]
        if route:
            cmd += ["--var", f"AFTER='{route}'", "--var", f"AFTER_AT={base_f}"]
        if cfg.get("sav"):
            cmd += ["--sav", str(cfg["sav"])]
    if cfg.get("shots"):
        cmd += ["--shots", cfg["shots"]]
    if cover:
        cmd += ["--debugger", "--script", str(STRVIEW)]

    log = run_dir / "emu.log"
    rc = pool.run_cmd(cmd, log, timeout=240)
    if rc == 0 and not cover:
        make_sheet(run_dir, out_png, cfg.get("cols", 2), cfg.get("zoom", 1))
    return rc


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--side", choices=("en", "jp", "both"), default="en")
    ap.add_argument("--only", nargs="*", help="subset of case names")
    ap.add_argument("--jobs", type=int, default=None)
    ap.add_argument("--cover", action="store_true", help="EN coverage run with --debugger + stringview.lua")
    args = ap.parse_args()

    names = args.only if args.only else list(CASES.keys())
    bad = [n for n in names if n not in CASES]
    if bad:
        sys.exit(f"unknown cases: {bad}")

    sides = ["en"] if args.cover else (["en", "jp"] if args.side == "both" else [args.side])
    if args.cover and (ROOT / "build" / "strings.tsv").exists():
        cdir = ROOT / "work" / "qa" / "cover"
        cdir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "build" / "strings.tsv", cdir / "strings.tsv")
    jobs = [(s, n) for s in sides for n in names]
    if args.cover and args.jobs is None:
        jobs_n = 2
    else:
        jobs_n = args.jobs

    def marker(job):
        side, name = job
        base = ROOT / "work" / "qa" / ("cover" if args.cover else ("tour" if side == "en" else "tour_jp"))
        return base / "_runs" / name / "done.key"

    results = pool.run_pool(
        jobs,
        lambda j: run_job(j, args.cover),
        workers=jobs_n,
        key=lambda j: hash_key(j[1], j[0], args.cover),
        marker=marker,
    )
    failed = [j for j, st in results.items() if st.startswith("FAIL")]
    ok = len(results) - len(failed)
    print(f"tour done: {ok}/{len(results)} ok")
    for j in sorted(results):
        print(f"  {j[0]}:{j[1]} -> {results[j]}")
    if failed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
