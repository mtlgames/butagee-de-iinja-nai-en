"""Phase 7 ROM-level checks: write log + romdiff on SLPS_011.69 and MAP.BIN, asm hook branch safety,
combined font/gfx .AMI diff bounds, complete script insertion count, and leftover-Japanese scan."""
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
import gfx  # noqa: E402
import insert  # noqa: E402
import romdiff  # noqa: E402
import subs  # noqa: E402
import tim  # noqa: E402
from skill import SKILL  # noqa: E402


def _asm_ranges(sizes, tmp):
    """Derive every byte asm/text.asm touches in the EXE, MAP.BIN and RACE.BIN by assembling onto inverted dummy buffers."""
    z = insert.assemble(*(b"\x00" * n for n in sizes), [0xFF] * 96, tmp / "asm0")
    f = insert.assemble(*(b"\xFF" * n for n in sizes), [0x00] * 96, tmp / "asmf")
    return [_touched(a, b) for a, b in zip(z[:3], f[:3])]


def _touched(z, f):
    touched = [i for i in range(len(z)) if z[i] != 0x00 or f[i] != 0xFF]
    ranges = []
    for i in touched:
        if ranges and i == ranges[-1].stop:
            ranges[-1] = range(ranges[-1].start, i + 1)
        else:
            ranges.append(range(i, i + 1))
    return ranges


def _branch_targets_inside(buf, base_ram, file_hdr, lo, hi, skip_self=False):
    """Return branches/calls/raw-word pointers in buf landing strictly inside (lo, hi)."""
    body = buf[file_hdr:]
    hits = []
    for off in range(0, len(body) - 3, 4):
        pc = base_ram + off
        if skip_self and lo <= pc < hi:
            continue
        w = struct.unpack_from("<I", body, off)[0]
        if lo < w < hi:
            hits.append((hex(pc), "ptr", hex(w)))
        op = (w >> 26) & 0x3F
        tgt = None
        if op in (0x02, 0x03):  # j, jal
            tgt = ((pc + 4) & 0xF0000000) | ((w & 0x03FFFFFF) << 2)
        elif op in (0x01, 0x04, 0x05, 0x06, 0x07):  # regimm / beq / bne / blez / bgtz
            imm = w & 0xFFFF
            simm = imm - 0x10000 if imm & 0x8000 else imm
            tgt = pc + 4 + (simm << 2)
        if tgt is not None and lo < tgt < hi:
            hits.append((hex(pc), f"op{op:02x}", hex(tgt)))
    return hits


class RomDiffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.unpack()
        cls.tmp_obj = tempfile.TemporaryDirectory(prefix="romdiff_test_")
        cls.tmp = Path(cls.tmp_obj.name)
        cls.texts = insert.script_texts()
        cls.entries = insert.load_script()
        cls.writes = {}
        cls.files, cls.bank_used = insert.patched_files(cls.texts, cls.tmp / "asm", writes=cls.writes)
        cls.orig_exe = (extract.DISC_ORIG / extract.EXE_REL).read_bytes()
        cls.orig_map = (extract.DISC_ORIG / extract.MAP_REL).read_bytes()
        cls.orig_race = (extract.DISC_ORIG / insert.RACE_REL).read_bytes()
        cls.asm_ranges, cls.map_asm_ranges, cls.race_asm_ranges = _asm_ranges(
            [len(cls.orig_exe), len(cls.orig_map), len(cls.orig_race)], cls.tmp)

    @classmethod
    def tearDownClass(cls):
        cls.tmp_obj.cleanup()

    def test_every_translatable_entry_written(self):
        want_ids = {e["id"] for e in self.entries if e["status"] not in ("data", "empty")}
        self.assertEqual(set(self.texts.keys()), want_ids)
        for e in self.entries:
            if e["status"] == "data":
                self.assertNotIn(e["id"], self.texts)
                off = int(e["off"], 16)
                buf = self.files[e["file"]]
                orig = (extract.DISC_ORIG / e["file"]).read_bytes()
                self.assertEqual(buf[off:off + e["slot_len"]], orig[off:off + e["slot_len"]], e["id"])

    def test_expected_file_set_and_sizes(self):
        plans = gfx.plans(extract.DISC_ORIG)
        atlas = (extract.DISC_ORIG / insert.FONT_AMI).read_bytes()[insert.FONT_OFF:insert.FONT_OFF + 0x8000]
        font_amis = {
            ami.relative_to(extract.DISC_ORIG).as_posix()
            for ami in extract.DISC_ORIG.rglob("*.AMI")
            if atlas in ami.read_bytes()
        }
        want_files = {extract.EXE_REL, extract.MAP_REL, insert.RACE_REL, subs.DUMMY_REL} | set(plans.keys()) | font_amis
        self.assertEqual(set(self.files.keys()), want_files)
        for rel, data in self.files.items():
            self.assertEqual(len(data), (extract.DISC_ORIG / rel).stat().st_size, rel)

    def test_exe_romdiff_and_writes(self):
        new_exe = self.files[extract.EXE_REL]
        exe_writes = self.writes[extract.EXE_REL]
        errs, ok = romdiff.check(self.orig_exe, new_exe, self.asm_ranges, exe_writes)
        self.assertEqual(errs, [], "\n".join(errs[:20]))
        self.assertGreater(ok, 0)
        # Every write must land inside a non-data, non-empty script entry slot.
        allowed_slots = [
            (int(e["off"], 16), int(e["off"], 16) + e["slot_len"])
            for e in self.entries
            if e["file"] == extract.EXE_REL and e["status"] not in ("data", "empty")
        ]
        for off, _, new_b, by in exe_writes:
            end = off + len(new_b)
            self.assertTrue(
                any(a <= off and end <= b for a, b in allowed_slots),
                f"write {by} at {off:#x}-{end:#x} outside script slots",
            )

    def test_map_romdiff_and_writes(self):
        new_map = self.files[extract.MAP_REL]
        map_writes = self.writes[extract.MAP_REL]
        errs, ok = romdiff.check(self.orig_map, new_map, self.map_asm_ranges, map_writes)
        self.assertEqual(errs, [], "\n".join(errs[:20]))
        self.assertGreater(ok, 0)

    def test_race_romdiff(self):
        errs, _ = romdiff.check(self.orig_race, self.files[insert.RACE_REL], self.race_asm_ranges, [])
        self.assertEqual(errs, [], "\n".join(errs[:20]))
        self.assertEqual(sum(len(r) for r in self.race_asm_ranges), 4 * len(insert.RACE_HOOK_ORIG))

    def test_ami_changes_stay_in_planned_gfx_and_font(self):
        plans = gfx.plans(extract.DISC_ORIG)
        atlas = (extract.DISC_ORIG / insert.FONT_AMI).read_bytes()[insert.FONT_OFF:insert.FONT_OFF + 0x8000]
        for rel, new in sorted(self.files.items()):
            if not rel.endswith(".AMI"):
                continue
            orig = (extract.DISC_ORIG / rel).read_bytes()
            allowed = []
            if rel in plans:
                found = tim.scan(orig)
                for n in plans[rel]:
                    t = found[n]
                    allowed.append((t.pix, t.pix + t.size))
            pos = 0
            while (hit := orig.find(atlas, pos)) >= 0:
                allowed.append((hit, hit + len(atlas)))
                pos = hit + len(atlas)
            allowed_ranges = [range(a, b) for a, b in allowed]
            errs, _ = romdiff.check(orig, new, allowed_ranges, [])
            self.assertEqual(errs, [], f"{rel}: {errs[:10]}")

    def test_hook_does_not_swallow_branch_targets(self):
        lo, hi = insert.HOOK, insert.HOOK_END
        self.assertEqual(_branch_targets_inside(self.orig_exe, extract.EXE_BASE, extract.EXE_HDR, lo, hi, True), [])
        self.assertEqual(_branch_targets_inside(self.orig_map, extract.OV_BASE, 0, lo, hi), [])
        for ov in ("END_G.BIN", "EVENT.BIN", "RACE.BIN"):
            data = (extract.DISC_ORIG / "D/BIN" / ov).read_bytes()
            self.assertEqual(_branch_targets_inside(data, extract.OV_BASE, 0, lo, hi), [], ov)

    def test_no_leftover_japanese_in_exe_map_and_bank(self):
        jp_left = Path(SKILL) / "scripts/jp_left.py"
        orig_exe_p = self.tmp / "orig_exe"
        new_exe_p = self.tmp / "new_exe"
        orig_map_p = self.tmp / "orig_map"
        new_map_p = self.tmp / "new_map"
        known_p = self.tmp / "known_exe.txt"
        orig_exe_p.write_bytes(self.orig_exe)
        new_exe_p.write_bytes(self.files[extract.EXE_REL])
        orig_map_p.write_bytes(self.orig_map)
        new_map_p.write_bytes(self.files[extract.MAP_REL])
        known_p.write_text(
            "004728 save_magic #1 (status=data, checked byte-for-byte on load)\n"
            "005098 save_magic #2 (status=data, checked byte-for-byte on load)\n",
            encoding="utf-8",
        )
        for label, cmd in [
            ("exe", [str(new_exe_p), "--sjis", "--orig", str(orig_exe_p), "--known", str(known_p), "--min", "3"]),
            ("map", [str(new_map_p), "--sjis", "--orig", str(orig_map_p), "--min", "3"]),
            ("bank", [str(new_exe_p), "--sjis", "--range", "6780-74bc", "--kanji-runs", "--min", "2"]),
        ]:
            r = subprocess.run([sys.executable, "-X", "utf8", str(jp_left), *cmd], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{label}: {r.stdout}{r.stderr}")


if __name__ == "__main__":
    unittest.main()
