"""Roundtrip, coverage, and non-clobber tests for Phase 4 text extraction."""
import json
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import extract  # noqa: E402
from tbl import Table  # noqa: E402

ESC_RE = re.compile(r"\[[0-9A-Fa-f]{2}\]")


def _load_script_files():
    out = {}
    for p in sorted(extract.SCRIPT_DIR.glob("*.json")):
        out[p.name] = json.loads(p.read_text(encoding="utf-8"))
    return out


def _atlas_codes(exe_bytes):
    kanji_tbl = struct.unpack_from("<61I", exe_bytes, 0x86980)
    codes = {0x8140, 0x815B, 0x8175, 0x8176}
    codes.update(range(0x829F, 0x82F2))
    codes.update(c for c in range(0x8340, 0x8397) if c != 0x837F)
    codes.update(range(0x8260, 0x827A))
    codes.update(kanji_tbl)
    return codes


def _find_uncovered_runs(buf, start_off, covered, atlas):
    def is_cov(off):
        return any(a <= off < b for a, b in covered)

    hits = []
    i = start_off
    while i < len(buf) - 1:
        if is_cov(i):
            i += 1
            continue
        code = (buf[i] << 8) | buf[i + 1]
        if code in atlas:
            j = i
            while j < len(buf) - 1 and not is_cov(j) and ((buf[j] << 8) | buf[j + 1]) in atlas:
                j += 2
            if j - i >= 4:
                s = buf[i:j].decode("cp932", errors="replace")
                if any(c not in "\u3000０" for c in s):
                    hits.append((i, j, s))
            i = j
            continue
        i += 1
    return hits


def _static_draw_text_targets(data, base_ram, file_hdr):
    body = data[file_hdr:]
    jal_op = (3 << 26) | ((extract.DRAW_TEXT >> 2) & 0x3FFFFFF)
    targets = []
    for off in range(0, len(body) - 3, 4):
        if struct.unpack_from("<I", body, off)[0] != jal_op:
            continue
        call_addr = base_ram + off
        # Track constant lui/addiu/ori values in the window ending with the delay slot.
        regs = {}
        start = max(0, off - 24 * 4)
        for p in range(start, min(len(body), off + 8), 4):
            w = struct.unpack_from("<I", body, p)[0]
            op = (w >> 26) & 0x3F
            rs = (w >> 21) & 0x1F
            rt = (w >> 16) & 0x1F
            rd = (w >> 11) & 0x1F
            imm = w & 0xFFFF
            simm = imm - 0x10000 if imm & 0x8000 else imm
            if op == 0x0F:
                regs[rt] = (imm << 16) & 0xFFFFFFFF
            elif op == 0x09:
                if rs in regs:
                    regs[rt] = (regs[rs] + simm) & 0xFFFFFFFF
                else:
                    regs.pop(rt, None)
            elif op == 0x0D:
                if rs in regs:
                    regs[rt] = (regs[rs] | imm) & 0xFFFFFFFF
                else:
                    regs.pop(rt, None)
            elif op == 0x00:
                fn = w & 0x3F
                if fn == 0x21 and rt == 0:
                    if rs in regs:
                        regs[rd] = regs[rs]
                    else:
                        regs.pop(rd, None)
                elif fn not in (0x08, 0x09):
                    regs.pop(rd, None)
            elif op in (0x20, 0x21, 0x23, 0x24, 0x25):
                regs.pop(rt, None)
            elif op == 0x03 and base_ram + p != call_addr:
                regs.clear()
        if 4 in regs and base_ram <= regs[4] < base_ram + len(body):
            targets.append((call_addr, regs[4]))
    return targets


class ExtractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.unpack()
        cls.tbl = Table.load(extract.TBL_PATH)
        cls.exe = (extract.DISC_ORIG / extract.EXE_REL).read_bytes()
        cls.map_bin = (extract.DISC_ORIG / extract.MAP_REL).read_bytes()
        cls.files = {extract.EXE_REL: cls.exe, extract.MAP_REL: cls.map_bin}
        cls.scripts = _load_script_files()

    def test_tbl_is_bijective(self):
        self.assertEqual(len(self.tbl.dec), len(self.tbl.enc))
        self.assertGreaterEqual(len(self.tbl.dec), 260)

    def test_roundtrip_all_entries(self):
        seen_ids = set()
        total = 0
        for fname, entries in sorted(self.scripts.items()):
            for e in entries:
                total += 1
                self.assertNotIn(e["id"], seen_ids, f"duplicate id {e['id']} in {fname}")
                seen_ids.add(e["id"])
                self.assertLess(e["raw_len"], e["slot_len"], f"no NUL room for {e['id']}")
                off = int(e["off"], 16)
                buf = self.files[e["file"]]
                orig = buf[off : off + e["raw_len"] + 1]
                self.assertEqual(orig[-1], 0, f"missing NUL at end of {e['id']}")
                if e.get("encoding") == "ascii":
                    encoded = e["jp"].encode("ascii")
                else:
                    self.assertIsNone(ESC_RE.search(e["jp"]), f"unknown escape in {e['id']}: {e['jp']!r}")
                    encoded = self.tbl.encode(e["jp"])
                self.assertEqual(encoded + b"\x00", orig, f"roundtrip mismatch for {e['id']}")
        self.assertEqual(total, 283)

    def test_matches_fresh_extract(self):
        fresh = extract.extract_all(disc_dir=extract.DISC_ORIG, tbl_path=extract.TBL_PATH)
        self.assertEqual(sorted(self.scripts.keys()), sorted(fresh.keys()))
        for fname in sorted(fresh.keys()):
            got = self.scripts[fname]
            want = fresh[fname]
            self.assertEqual(len(got), len(want), f"entry count mismatch in {fname}")
            for g, w in zip(got, want):
                for key in ("id", "file", "off", "ram", "raw_len", "slot_len", "fixed", "group", "ptrs", "jp"):
                    self.assertEqual(g[key], w[key], f"{fname} {w['id']} field {key}")

    def test_no_uncovered_atlas_runs(self):
        atlas = _atlas_codes(self.exe)
        exe_cov = extract.covered_ranges(extract.EXE_REL) + [(0x86980, 0x86A74)]  # kanji lookup table
        map_cov = extract.covered_ranges(extract.MAP_REL)
        self.assertEqual(_find_uncovered_runs(self.exe, extract.EXE_HDR, exe_cov, atlas), [])
        self.assertEqual(_find_uncovered_runs(self.map_bin, 0, map_cov, atlas), [])
        for ov_name in ("END_G.BIN", "EVENT.BIN", "RACE.BIN"):
            ov = (extract.DISC_ORIG / "D" / "BIN" / ov_name).read_bytes()
            self.assertEqual(_find_uncovered_runs(ov, 0, [], atlas), [], f"uncovered run in {ov_name}")

    def test_all_static_draw_text_callers_covered(self):
        ram_set = {
            (e["file"], int(e["ram"], 16))
            for entries in self.scripts.values()
            for e in entries
        }
        exe_targets = _static_draw_text_targets(self.exe, extract.EXE_BASE, extract.EXE_HDR)
        map_targets = _static_draw_text_targets(self.map_bin, extract.OV_BASE, 0)
        self.assertGreaterEqual(len(exe_targets), 75)
        self.assertGreaterEqual(len(map_targets), 20)
        for call_addr, tgt in exe_targets:
            self.assertIn((extract.EXE_REL, tgt), ram_set, f"EXE caller {call_addr:#x} -> {tgt:#x} uncovered")
        for call_addr, tgt in map_targets:
            self.assertIn((extract.MAP_REL, tgt), ram_set, f"MAP caller {call_addr:#x} -> {tgt:#x} uncovered")

    def test_no_clobber_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            sample = out_dir / "map_race.json"
            data = json.loads((extract.SCRIPT_DIR / "map_race.json").read_text(encoding="utf-8"))
            data[0]["en"] = "KEEP_ME"
            sample.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
            r = subprocess.run(
                [sys.executable, "-X", "utf8", str(ROOT / "tools" / "extract.py"), "--out", str(out_dir)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            after = json.loads(sample.read_text(encoding="utf-8"))
            self.assertEqual(after[0]["en"], "KEEP_ME")


if __name__ == "__main__":
    unittest.main()
