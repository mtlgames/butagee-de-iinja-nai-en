# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. Last build: `build/butagee_en.bin` (identity, 574,189,056 B, SHA-1 `1a9ea3c422c286ae5c9fa1b3f275e5829ad913e2`, smoke ok 2600 frames).
- **Done:**
  - Phase 0 (2026-12-21): repo wired, emulator and disc tools fetched, dump hash recorded, original disc boots
    headless, pad input and Lua work, guard hook blocks the `sed -i` canary in session.
  - Phase 1 (2026-12-21): full recon documented in `docs/re/` (`disc.md`, `text.md`, `font.md`, `graphics.md`).
    Disc extracted (`work/disc_orig/`, 434 files). Found CDBLIB location table in `SLPS_011.69` (`0x7c430`/`0x7d1c8`),
    overlay load base `0x800c4980`, single active Shift-JIS draw routine `0x80029f2c` (97 callers in EXE, 33 in
    `MAP.BIN`, 0 in other overlays), custom 256×256 4bpp font atlas (18 identical copies, 61 kanji/symbols at
    `0x80096180`), and all TIM-drawn UI text across `.AMI` files (including 4× 91 race names, 4× 30 feed names,
    38× stat-up sheet, 11× `BARN01.AMI` identical blocks).
  - Phase 2 (2026-12-21): debug tool complete (`docs/re/scenes.md`, `tools/debug/warp.lua`, `tools/debug/scenes.tsv`,
    `tools/debug/stringview.lua`, `tools/debug/save.py`, `tools/debug/save_layout.md`). Mapped master scene byte
    `0x800c2768`, title ready flag `0x800bc0ac`, Barn submenu/cursor/exit (`0x800bff30`, `0x800be9ac`, `0x800be308`),
    minigame selectors (`0x800c4930`, `0x800bdb9c`), and save struct (`0x800c3070`, `0x4d4` B, XOR checksum at
    `blk+0x6fe` via `0x8002fed4`/`0x8002ffa0`). Verified `scene_states.py regen` exits 0 with 24/24 ok (22 scenes in
    `work/states/` + `work/saves/base.mcd` and edited `work/saves/rich.mcd` loading with `money=99999`, `date=615`).
    Verified `stringview.lua` renders swapped Shift-JIS text cleanly inside the game's own box and logs `TEXT <id>`.
  - Phase 3 (2026-12-21): identity build complete (`tools/build.py`, `tests/test_identity.py`). Calls
    `check_rom.check()` first, unpacks with `dumpsxiso` using relative paths into `work/disc_orig/` +
    `work/disc_orig.xml` (verified by `verify_xml_relative()`), and repacks with `mkpsxiso` 2.30 to
    `build/butagee_en.bin` + `.cue`. Full unpack+repack verified byte-identical to `rom.sha1`
    (`1a9ea3c422c286ae5c9fa1b3f275e5829ad913e2`, 574,189,056 B, 3.5s). `tests.test_identity` (2 tests),
    `tools/check.py` (5 tests), and headless smoke (`emu.py --frames 2600 --smoke`) all pass.
- **Next:** Phase 4 (extract): copy `scripts/tbl.py` into `tools/`, extract all dialogue/UI strings from
  `SLPS_011.69` and `D/BIN/MAP.BIN` (and verify no other overlays/files hold text) into `script/` JSON with `jp`,
  empty `en`, pointer/reference info, and roundtrip + coverage tests against the original disc.
- **Open bugs:** none.
- **Not verified:** keyboard input in the PCSX-Redux window. Its default bindings are set, but it only reads keys while
  focused, and Windows refused to give an unattended launch the focus. Headless pad input is what the tools use.
- **Waiting on the user:** nothing.
