# Disc, executable, and archive formats

Verified against `rom/'Butagee' de Iinja Nai (Japan).bin/.cue` (`SLPS-01169`, SHA-1 in `rom.sha1`).

## Disc layout (verified)
- Single MODE2/2352 data track, 244,128 sectors (574,189,056 bytes).
- `dumpsxiso` 2.30 extracts **434 files** across **11 directories** (`work/disc_orig/`).
- `SYSTEM.CNF`: `BOOT = cdrom:\SLPS_011.69;1`, `TCB = 4`, `EVENT = 10`, `STACK = 801fff00`.
- `LOCAT1.DAT` (21,116 B) and `LOCAT2.DAT` (3,038 B): literal C source text listing all 434 disc files (`{"NAME;1", mm, ss, sectors},` and `0xff,`). Leftover build artifacts.

## Hardcoded CDBLIB file location table in `SLPS_011.69` (verified)
- Runtime CD library: `CDBLIB  Version 1.05`.
- Filename string pool: `SLPS_011.69` file `0x00800..0x023cc` (RAM `0x80010000..0x80011bcc`), starting with `\GOGOPIG` then all 434 ISO names (`___DUMMY.DAT;1` .. `DAVOIV000.STR;1`).
- Main table: **434 entries** × 8 bytes at file **`0x7c430..0x7d1c0`** (RAM **`0x8008bc30..0x8008c9c0`**): `(u32 name_ptr, u8 min, u8 sec, u16 sectors)` — verified via `disasm.py` at `0x800180e4` and `0x80018888`.
- Frame byte table: **434 bytes** at file **`0x7d1c8..0x7d37a`** (RAM **`0x8008c9c8..0x8008cb7a`**): `u8 frame` — verified byte-for-byte match with `LOCAT2.DAT` (and xref at `0x800183f0`, `0x8001892c`).
- Note for rebuilds (phases 3 & 7): if any file changes size or LBA, either keep original LBAs (same-size TIM edits) or update both `0x7c430` and `0x7d1c8` from the new `mkpsxiso` layout.

## PS-X EXE header (`SLPS_011.69`, verified)
- File size: `0xa4800` (673,792 B) = `0x800` header + `0xa4000` body.
- Text load address: **`0x80010000`..`0x800b4000`** (`RAM = file_off + 0x8000f800`).
- Entry `pc0`: `0x8006cc64`. Stack `sp`: `0x801ffff0`. `$gp`: `0x800b3d28` (set at `0x8006cce4`).
- Zero-run candidates (NOT yet proven free with `watch.lua` — verify before use):
  - `0x8b6b5..0x8c720` (4,203 B, RAM `0x8009aeb5..0x8009bf20`)
  - `0x8c7b8..0x8c95a` (418 B), `0x8c95c..0x8cb5e` (514 B)
  - `0x8de70..0x8e100` (656 B), `0x9330b..0x93410` (261 B)
  - `0xa3da4..0xa41b9` (1,045 B), `0xa4520..0xa4800` (736 B)

## Overlays (`D/BIN/*.BIN`, verified load base)
- Load address pointer at `SLPS_011.69` file `0x60ec` (RAM `0x800158ec`) = **`0x800c4980`**.
- Verified by `jal 0x800c4aa4` after loading `END_G.BIN` (`0x80021248`) and internal RAM pointers in `EVENT.BIN` (`0x800c64e8+`) and `MAP.BIN` (`0x800c608c+`).
- Each file starts with a 4-byte overlay ID:

| File | ID | Size | RAM end (base `0x800c4980`) | Text / `jal 0x80029f2c` |
|---|---|---|---|---|
| `D/BIN/END_G.BIN` | 7 | `0x03b64` (15,204 B) | `0x800c84e4` | none found |
| `D/BIN/EVENT.BIN` | 6 | `0x12b2c` (76,588 B) | `0x800d74ac` | none found |
| `D/BIN/MAP.BIN` | 5 | `0x1afa8` (110,504 B) | `0x800df928` | 41+ SJIS strings, 33 callers |
| `D/BIN/RACE.BIN` | 4 | `0x2585a` (153,690 B) | `0x800ea1da` | none found |

## `.AMI` graphics containers (verified)
Most `.AMI` files are **uncompressed back-to-back standard PS1 TIM images** (tag `0x10`, flags `0x08`/`0x09`), no archive header, zero remainder. Exceptions:

- `D/S/ENDING.AMI`: 4-byte prefix `62 0d 0a 1a`, then 28 TIMs to EOF (`rem = 0`).
- `D/S/SO.AMI`: 17 TIMs (`0x0..0xa9282`) + 17,774 B trailing non-TIM data (guess: leftover/unused data or raw buffer; inspect before editing).
- `D/E/TLE.AMI`: 20 TIMs (`0x0..0x3ad7c`) + 227,200 B trailing data (starts with 0x100 zero padding then `0d 00 0b 00 ...`, guess: sprite/3D/layout data).
- `D/TIM/RACE_TIT.AMI`: 91 × 8bpp 256×48 TIMs at fixed stride **`0x3800`** (14,336 B), zero-padded slots.
- `D/TIM/CHAR_V.AMI`: 1,667,072 B, 11 × 4bpp TIMs starting at `0x10800`, stride `0x25000` (guess: pig sprite textures).
- `D/TIM/CHAR.AMI`: 92,454,912 B, starts with `0xff` padding; TIMs at `0x31800`, `0x5a000`, `0x82800`, etc. (guess: 3D/sprite pig character sheets).
- `D/TIM/COURSE.AMI`: 30,375,936 B, raw/TIM course textures (TIM headers from `0x200`).
- `D/E/SLE.AMI` (151,520 B): 14 TIMs from `0x800`, the pig select screen (`graphics.md`).
- `D/E/BRI.AMI` (24,640 B), `D/E/VIC.AMI` (20,104 B): non-TIM data (`VIC.AMI` loaded before `voice_load_ok`).

## Audio & video streams (verified headers)
- `D/AVOI/V000.STR`..`V215.STR`: 216 files (289.8 MB), 2336-byte Mode 2 XA voice streams.
- `D/MOV/PIG_GAME.STR` (21.4 MB, 9,161 × 2336 B) and `D/MOV/SLGMOVIE.STR` (4.95 MB, 2,119 × 2336 B): PS1 MDEC+XA movies (headers verified, content/speech not yet inspected).
- `D/SND/*.VA` / `*.VB`: 71 pairs (142 files, 16.0 MB), Sony PSX sound banks (`SOUNDLIB Version 3.01`, `SsVabOpenHead`/`SsVabTransBody`).
