"""extract.py: extract all verified text strings from SLPS_011.69 and D/BIN/MAP.BIN into script/*.json.

Reads work/disc_orig/ (extracted from the clean original disc) and decodes every string via tools/tbl.py + tbl/jp.tbl.
Never clobbers existing script/*.json files unless --force is given.

Usage:
    python -X utf8 tools/extract.py            # write missing script/*.json files
    python -X utf8 tools/extract.py --force    # overwrite script/*.json files
    python -X utf8 tools/extract.py --summary  # print per-file counts without writing
"""
import argparse
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from tbl import Table  # noqa: E402

DISC_ORIG = ROOT / "work" / "disc_orig"
TBL_PATH = ROOT / "tbl" / "jp.tbl"
SCRIPT_DIR = ROOT / "script"

EXE_REL = "SLPS_011.69"
EXE_HDR = 0x800
EXE_BASE = 0x80010000  # RAM = file_off + 0x8000f800 for file_off >= 0x800

MAP_REL = "D/BIN/MAP.BIN"
OV_BASE = 0x800C4980  # RAM = file_off + 0x800c4980

DRAW_TEXT = 0x80029F2C

# Complete, verified map of text blocks (file offsets, inclusive start, exclusive end).
# Every entry has: (out_json, rel_path, base_ram, file_hdr, kind, start, end, stride_or_none, group, notes_map, status_override)
BLOCKS = [
    # --- SLPS_011.69 ---
    ("exe_memcard.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x04088, 0x04535, None, "memcard_msg", {}, None),
    ("exe_memcard.json", EXE_REL, EXE_BASE, EXE_HDR, "ascii_data", 0x04580, 0x04592, None, "save_id",
     {0x04580: "PS1 memory card filename ID; compared byte-for-byte — DO NOT translate"}, "data"),
    ("exe_memcard.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x04594, 0x045D3, None, "save_title",
     {0x04594: "PS1 BIOS memory card block title (BIOS Shift-JIS font)"}, None),
    ("exe_memcard.json", EXE_REL, EXE_BASE, EXE_HDR, "fixed", 0x045D4, 0x046B0, 0x14, "pig_name_bios",
     {"_all": "PS1 BIOS save-title pig name (uses ー, padded with fullwidth spaces to 18 B)"}, None),
    ("exe_memcard.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x04728, 0x04739, None, "save_magic",
     {0x04728: "Save-file magic string passed to 0x8002e080 (copy #1); DO NOT translate"}, "data"),

    ("exe_system.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x047E8, 0x04895, None, "config_menu", {}, None),
    ("exe_system.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x05098, 0x050A9, None, "save_magic",
     {0x05098: "Save-file magic string passed to 0x8002e080 (copy #2); DO NOT translate"}, "data"),

    ("exe_vs.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x051C8, 0x0525B, None, "vs_entry_ui", {}, None),
    ("exe_vs.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x05298, 0x052D5, None, "vs_entry_status", {}, None),
    ("exe_vs.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x05364, 0x053C5, None, "vs_exit_confirm", {}, None),
    ("exe_vs.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x0543C, 0x05879, None, "vs_memcard_msg", {}, None),

    ("exe_pigs.json", EXE_REL, EXE_BASE, EXE_HDR, "fixed", 0x06628, 0x0677E, 0x13, "pig_name_all", {}, None),
    ("exe_commentary.json", EXE_REL, EXE_BASE, EXE_HDR, "fixed", 0x06780, 0x074BC, 0x4D, "commentary", {}, None),

    ("exe_barn.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x86A74, 0x86A93, None, "time_label",
     {0x86A74: "Duplicate #1 of playtime units (cf. exe_0056a4, exe_087428)"}, None),
    ("exe_barn.json", EXE_REL, EXE_BASE, EXE_HDR, "cstrs", 0x87428, 0x87447, None, "time_label",
     {0x87428: "Duplicate #2 of playtime units (cf. exe_0056a4, exe_086a74)"}, None),
    ("exe_pigs.json", EXE_REL, EXE_BASE, EXE_HDR, "fixed", 0x89CEC, 0x89DBD, 0x13, "pig_name_main",
     {"_all": "Main 11 pig names (matches first 11 entries of pig_name_all)"}, None),
    ("exe_barn.json", EXE_REL, EXE_BASE, EXE_HDR, "fixed", 0x89EBC, 0x89F31, 0x0D, "barn_menu", {}, None),
    ("exe_barn.json", EXE_REL, EXE_BASE, EXE_HDR, "fixed", 0x89FC0, 0x8A3E0, 0x21, "feed_desc_barn",
     {"_all": "Barn feed description (copy #1; copy #2 in MAP.BIN feed_desc_shop; entry 0 differs)"}, None),

    # --- D/BIN/MAP.BIN ---
    ("map_shop.json", MAP_REL, OV_BASE, 0, "fixed", 0x00278, 0x00698, 0x21, "feed_desc_shop",
     {"_all": "Shop feed description (copy #2; copy #1 in SLPS_011.69 feed_desc_barn; entry 0 differs)"}, None),
    ("map_shop.json", MAP_REL, OV_BASE, 0, "cstrs", 0x00698, 0x006A9, None, "shop_choice", {}, None),
    ("map_race.json", MAP_REL, OV_BASE, 0, "cstrs", 0x00760, 0x007E5, None, "race_bet_ui", {}, None),
    ("map_race.json", MAP_REL, OV_BASE, 0, "cstrs", 0x00A30, 0x00A53, None, "race_hub_menu", {}, None),
]

# Ranges inside exe_memcard / map_race that hold labels rather than sentences.
GROUP_OVERRIDES = {
    0x04520: "memcard_label",  # ＳＡＶＥ
    0x0452C: "memcard_label",  # ＬＯＡＤ
    0x056A4: "time_label",     # playtime units inside VS memcard block
}


def file_to_ram(off, base_ram, file_hdr):
    return off - file_hdr + base_ram


def ram_to_file(ram, base_ram, file_hdr):
    return ram - base_ram + file_hdr


def build_mips_xrefs(data, base_ram, file_hdr):
    """Return dict: target_ram -> sorted list of reference tags ('ptr:0x...', 'lui:0x...')."""
    body = data[file_hdr:]
    refs = {}
    # 1. Aligned pointer words pointing inside [base_ram, base_ram + len(body))
    hi_lim = base_ram + len(body)
    for off in range(0, len(body) - 3, 4):
        w = struct.unpack_from("<I", body, off)[0]
        if base_ram <= w < hi_lim:
            refs.setdefault(w, set()).add(f"ptr:{base_ram + off:#x}")
    # 2. lui + addiu/ori/load/store pairs (matching within 16 instructions)
    pending = {}  # reg -> (hi_val, ins_addr)
    for off in range(0, len(body) - 3, 4):
        w = struct.unpack_from("<I", body, off)[0]
        pc = base_ram + off
        op = (w >> 26) & 0x3F
        rs = (w >> 21) & 0x1F
        rt = (w >> 16) & 0x1F
        imm = w & 0xFFFF
        if op == 0x0F:  # lui
            pending[rt] = ((imm << 16) & 0xFFFFFFFF, pc)
        elif op in (0x09, 0x0D, 0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B):
            if rs in pending:
                hi_val, hi_pc = pending[rs]
                if pc - hi_pc <= 16 * 4:
                    lo = imm if op == 0x0D else (imm - 0x10000 if imm & 0x8000 else imm)
                    tgt = (hi_val + lo) & 0xFFFFFFFF
                    if base_ram <= tgt < hi_lim:
                        refs.setdefault(tgt, set()).add(f"lui:{hi_pc:#x}")
            if op in (0x09, 0x0D, 0x20, 0x21, 0x23, 0x24, 0x25):
                pending.pop(rt, None)
        elif op == 0x03:  # jal clears caller-saved tracking conservatively
            for r in range(1, 16):
                pending.pop(r, None)
            pending.pop(24, None)
            pending.pop(25, None)
    return {k: sorted(v) for k, v in refs.items()}


def make_id(rel_path, off):
    prefix = "exe" if rel_path == EXE_REL else "map"
    return f"{prefix}_{off:06x}"


def extract_block(data, tbl, xrefs, spec):
    out_json, rel_path, base_ram, file_hdr, kind, start, end, stride, group, notes_map, status_override = spec
    entries = []
    all_note = notes_map.get("_all", "")

    if kind == "ascii_data":
        nul = data.find(b"\x00", start, end)
        if nul == -1:
            nul = end
        raw = data[start:nul]
        ram = file_to_ram(start, base_ram, file_hdr)
        entries.append({
            "id": make_id(rel_path, start),
            "file": rel_path,
            "off": f"{start:#08x}",
            "ram": f"{ram:#x}",
            "raw_len": len(raw),
            "slot_len": end - start,
            "fixed": True,
            "encoding": "ascii",
            "group": group,
            "ptrs": xrefs.get(ram, []),
            "jp": raw.decode("ascii"),
            "en": "",
            "status": status_override or "data",
            "notes": notes_map.get(start, all_note),
        })
        return entries

    if kind == "fixed":
        assert (end - start) % stride == 0, f"{out_json} {start:#x}..{end:#x} not multiple of {stride:#x}"
        for off in range(start, end, stride):
            chunk = data[off : off + stride]
            nul = chunk.find(b"\x00")
            if nul == -1:
                raise ValueError(f"missing NUL in fixed slot {rel_path} {off:#x} (stride {stride:#x})")
            raw = chunk[:nul]
            text, used = tbl.decode(raw, 0, length=len(raw))
            assert used == len(raw)
            ram = file_to_ram(off, base_ram, file_hdr)
            status = status_override or ("empty" if len(raw) == 0 else "todo")
            note = notes_map.get(off, all_note)
            if len(raw) == 0 and not note:
                note = "empty slot in original ROM"
            entries.append({
                "id": make_id(rel_path, off),
                "file": rel_path,
                "off": f"{off:#08x}",
                "ram": f"{ram:#x}",
                "raw_len": len(raw),
                "slot_len": stride,
                "fixed": True,
                "group": group,
                "ptrs": xrefs.get(ram, []),
                "jp": text,
                "en": "",
                "status": status,
                "notes": note,
            })
        return entries

    if kind == "cstrs":
        off = start
        while off < end:
            if data[off] == 0:
                off += 1
                continue
            nul = data.find(b"\x00", off, end)
            if nul == -1:
                raise ValueError(f"missing NUL in cstr block {rel_path} {off:#x}..{end:#x}")
            raw = data[off:nul]
            # Include trailing alignment NUL padding up to next non-zero byte (or block end).
            slot_end = nul + 1
            while slot_end < end and data[slot_end] == 0:
                slot_end += 1
            text, used = tbl.decode(raw, 0, length=len(raw))
            assert used == len(raw)
            ram = file_to_ram(off, base_ram, file_hdr)
            eff_group = GROUP_OVERRIDES.get(off, group) if rel_path == EXE_REL else group
            entries.append({
                "id": make_id(rel_path, off),
                "file": rel_path,
                "off": f"{off:#08x}",
                "ram": f"{ram:#x}",
                "raw_len": len(raw),
                "slot_len": slot_end - off,
                "fixed": False,
                "group": eff_group,
                "ptrs": xrefs.get(ram, []),
                "jp": text,
                "en": "",
                "status": status_override or "todo",
                "notes": notes_map.get(off, all_note),
            })
            off = slot_end
        return entries

    raise ValueError(f"unknown block kind: {kind}")


def extract_all(disc_dir=DISC_ORIG, tbl_path=TBL_PATH):
    """Extract all script files from disc_dir into {filename: [entries]}."""
    tbl = Table.load(tbl_path)
    cache = {}
    xrefs_cache = {}
    by_file = {}
    for spec in BLOCKS:
        out_json, rel_path, base_ram, file_hdr = spec[0], spec[1], spec[2], spec[3]
        if rel_path not in cache:
            cache[rel_path] = (Path(disc_dir) / rel_path).read_bytes()
            xrefs_cache[rel_path] = build_mips_xrefs(cache[rel_path], base_ram, file_hdr)
        entries = extract_block(cache[rel_path], tbl, xrefs_cache[rel_path], spec)
        by_file.setdefault(out_json, []).extend(entries)
    return by_file


def covered_ranges(rel_path):
    """Return sorted list of (start, end) file-offset tuples covered by BLOCKS for rel_path."""
    return sorted((s[5], s[6]) for s in BLOCKS if s[1] == rel_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="overwrite existing script/*.json files")
    ap.add_argument("--summary", action="store_true", help="print extraction counts without writing")
    ap.add_argument("--disc", type=Path, default=DISC_ORIG, help="extracted original disc directory")
    ap.add_argument("--out", type=Path, default=SCRIPT_DIR, help="output script directory")
    args = ap.parse_args()

    by_file = extract_all(disc_dir=args.disc, tbl_path=TBL_PATH)
    total = 0
    for fname, entries in sorted(by_file.items()):
        todo = sum(1 for e in entries if e["status"] == "todo")
        data_n = sum(1 for e in entries if e["status"] == "data")
        empty_n = sum(1 for e in entries if e["status"] == "empty")
        print(f"{fname:22s}: {len(entries):3d} entries (todo={todo}, data={data_n}, empty={empty_n})")
        total += len(entries)
        if not args.summary:
            out_path = args.out / fname
            out_path.parent.mkdir(parents=True, exist_ok=True)
            if out_path.exists() and not args.force:
                print(f"  skipped existing {out_path} (use --force to overwrite)")
                continue
            out_path.write_text(
                json.dumps(entries, indent=1, ensure_ascii=False) + "\n",
                encoding="utf-8",
                newline="\n",
            )
    print(f"Total: {total} entries across {len(by_file)} files")


if __name__ == "__main__":
    main()
