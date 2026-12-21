"""build.py: unpack the original disc (if needed) and rebuild build/butagee_en.bin + .cue.

Phase 3 is an identity build: unpack with dumpsxiso (relative paths in XML) and repack with mkpsxiso with no edits.
Calls check_rom.check() first so a wrong or missing dump fails immediately.
"""
import argparse
import hashlib
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import check_rom

ROM_DIR = ROOT / "rom"
ROM_BIN = ROM_DIR / "'Butagee' de Iinja Nai (Japan).bin"
ROM_CUE = ROM_DIR / "'Butagee' de Iinja Nai (Japan).cue"
WORK_DIR = ROOT / "work"
DISC_ORIG = WORK_DIR / "disc_orig"
DISC_ORIG_XML = WORK_DIR / "disc_orig.xml"
BUILD_DIR = ROOT / "build"
OUT_BIN = BUILD_DIR / "butagee_en.bin"
OUT_CUE = BUILD_DIR / "butagee_en.cue"


def _find_tool(name):
    exe = f"{name}.exe" if sys.platform == "win32" else name
    hits = sorted((ROOT / "tools" / "mkpsxiso").rglob(exe))
    if not hits:
        sys.exit(f"missing {exe} under tools/mkpsxiso/: fetch it with the skill's fetch_emu.py")
    return hits[0]


def sha1_file(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def expected_sha1(listing=ROOT / "rom.sha1"):
    for line in listing.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, name = line.split(None, 1)
        if name.strip().lstrip("*").endswith(".bin"):
            return digest.lower()
    sys.exit(f"no .bin SHA-1 entry found in {listing}")


def verify_xml_relative(xml_path):
    """Refuse an mkpsxiso XML whose license or directory_tree source is absolute."""
    root = ET.parse(xml_path).getroot()
    for elem in root.iter():
        for attr in ("file", "source"):
            val = elem.attrib.get(attr)
            if val is None:
                continue
            p = Path(val)
            # Treat both native absolute paths and POSIX/drive-letter forms as absolute.
            if p.is_absolute() or val.startswith(("/", "\\")) or (len(val) >= 2 and val[1] == ":"):
                raise ValueError(f"{xml_path}: <{elem.tag} {attr}=\"{val}\"> must be a relative path")


def unpack(force=False, out_dir=DISC_ORIG, xml_path=DISC_ORIG_XML, rom_cue=ROM_CUE, quiet=False):
    """Extract the original disc with relative paths written into the XML layout."""
    out_dir = Path(out_dir).resolve()
    xml_path = Path(xml_path).resolve()
    rom_cue = Path(rom_cue).resolve()
    if out_dir.parent != xml_path.parent:
        raise ValueError(f"out_dir ({out_dir}) and xml_path ({xml_path}) must share a parent directory")

    if not force and xml_path.is_file() and (out_dir / "SYSTEM.CNF").is_file():
        verify_xml_relative(xml_path)
        return out_dir, xml_path

    if force and out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    dumpsxiso = _find_tool("dumpsxiso")
    # Pass relative -x and -s with cwd=out_dir.parent so dumpsxiso stores relative paths in the XML.
    cmd = [str(dumpsxiso)]
    if quiet:
        cmd.append("-q")
    cmd += ["-x", out_dir.name, "-s", xml_path.name, str(rom_cue)]
    subprocess.run(cmd, cwd=out_dir.parent, check=True)
    verify_xml_relative(xml_path)
    return out_dir, xml_path


def build(out_bin=OUT_BIN, out_cue=OUT_CUE, identity=False, force_unpack=False, quiet=False):
    """Check the original dump, ensure it is unpacked, and repack the disc image."""
    t0 = time.monotonic()
    check_rom.check()
    unpack(force=force_unpack, quiet=quiet)

    out_bin = Path(out_bin).resolve()
    out_cue = Path(out_cue).resolve()
    out_bin.parent.mkdir(parents=True, exist_ok=True)
    out_cue.parent.mkdir(parents=True, exist_ok=True)

    mkpsxiso = _find_tool("mkpsxiso")
    cmd = [str(mkpsxiso), "-y"]
    if quiet:
        cmd.append("-q")
    cmd += ["-o", str(out_bin), "-c", str(out_cue), str(DISC_ORIG_XML)]
    subprocess.run(cmd, cwd=ROOT, check=True)

    got_size = out_bin.stat().st_size
    got_sha1 = sha1_file(out_bin)
    elapsed = time.monotonic() - t0

    if identity:
        want_size = ROM_BIN.stat().st_size
        want_sha1 = expected_sha1()
        if got_size != want_size or got_sha1 != want_sha1:
            sys.exit(
                f"identity mismatch: got {got_size} B / sha1 {got_sha1}, "
                f"expected {want_size} B / sha1 {want_sha1}"
            )

    print(f"built {out_bin} ({got_size} B) sha1={got_sha1} in {elapsed:.1f}s")
    return out_bin, out_cue, got_sha1


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--identity", action="store_true", help="verify output matches rom.sha1 byte-for-byte")
    ap.add_argument("--unpack", action="store_true", help="force re-unpacking work/disc_orig from the original disc")
    ap.add_argument("--out-bin", type=Path, default=OUT_BIN, help="output .bin path")
    ap.add_argument("--out-cue", type=Path, default=OUT_CUE, help="output .cue path")
    ap.add_argument("--quiet", "-q", action="store_true", help="suppress tool progress output")
    args = ap.parse_args()
    build(
        out_bin=args.out_bin,
        out_cue=args.out_cue,
        identity=args.identity,
        force_unpack=args.unpack,
        quiet=args.quiet,
    )


if __name__ == "__main__":
    main()
