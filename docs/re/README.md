# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [disc.md](disc.md) | Disc layout, CDBLIB file table (`0x7c430`/`0x7d1c8`), EXE header, overlays (`0x800c4980`), `.AMI`/`.STR` containers | verified (zero runs unverified) |
| [text.md](text.md) | Text draw routine (`0x80029f2c`), Shift-JIS format, `SLPS_011.69` & `D/BIN/MAP.BIN` string tables | verified (`tests/test_extract.py`, 283 entries, all callers & overlays audited) |
| [font.md](font.md) | 256×256 4bpp font atlas (19 copies), glyph grid & 61-entry kanji table (`0x80096180`) | verified |
| [engine.md](engine.md) | English VWF hook, text codes, string bank, traps (VS checksum, name centring), how boxes are measured | verified (marker and ruler builds; BIOS save title not seen) |
| [graphics.md](graphics.md) | Full graphics-text survey across all `.AMI` archives, multi-copy asset matrix | verified (`D/TIM/` & `.STR` to confirm in tour) |
| [scenes.md](scenes.md) | Top-level dispatcher, `0x800c2768` scene IDs, Barn submenus, minigame IDs, save struct base | verified (`work/states/`, 22 scenes + 2 saves) |
| [radio.md](radio.md) | Barn radio: programme bytecode, voice clips, clip clock, subtitle engine and data | verified in game (`work/qa/hq002_t5`) |
| [voices.md](voices.md) | Every caller that plays a voice clip, and which have no English yet | static search and transcripts; not listened to in game |
| [race-voice.md](race-voice.md) | Race commentary: voice tables, heap and VRAM gaps in a race, subtitle engine and data | verified in game (single race, VS race) |
