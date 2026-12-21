# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Last build: none (`tools/build.py` comes in phase 3).
- **Done:**
  - Phase 0 (2026-12-21): repo wired, emulator and disc tools fetched, dump hash recorded, original disc boots
    headless, pad input and Lua work, guard hook blocks the `sed -i` canary in session.
  - Phase 1 (2026-12-21): full recon documented in `docs/re/` (`disc.md`, `text.md`, `font.md`, `graphics.md`).
    Disc extracted (`work/disc_orig/`, 434 files). Found CDBLIB location table in `SLPS_011.69` (`0x7c430`/`0x7d1c8`),
    overlay load base `0x800c4980`, single active Shift-JIS draw routine `0x80029f2c` (97 callers in EXE, 33 in
    `MAP.BIN`, 0 in other overlays), custom 256×256 4bpp font atlas (18 identical copies, 61 kanji/symbols at
    `0x80096180`), and all TIM-drawn UI text across `.AMI` files (including 4× 91 race names, 4× 30 feed names,
    38× stat-up sheet, 11× `BARN01.AMI` identical blocks).
- **Next:** Phase 2 (debug tool): inspect game state/scene machine in `SLPS_011.69` (and `MAP.BIN`/`EVENT.BIN`/`RACE.BIN`/`END_G.BIN`),
  build `tools/debug/warp.lua` + `tools/debug/scenes.tsv` to reach barn, menus, shop, racecourse, races, minigames,
  odds, ceremony, game over, and ending from a cold boot; verify `scene_states.py regen` exits 0.
- **Open bugs:** none.
- **Not verified:** keyboard input in the PCSX-Redux window. Its default bindings are set, but it only reads keys while
  focused, and Windows refused to give an unattended launch the focus. Headless pad input is what the tools use.
- **Waiting on the user:** nothing.
