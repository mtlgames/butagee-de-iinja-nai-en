# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: not started. `build/butagee_en.bin` is verified by `tools/check.py` and passes smoke.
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
  - Phase 4 (2026-12-21): extraction complete (`tools/tbl.py`, `tbl/jp.tbl`, `tools/extract.py`, `script/*.json`,
    `tests/test_extract.py`). Audited all 97 `SLPS_011.69` callers (80 static, 17 dynamic) and all 33 `MAP.BIN`
    callers (22 static, 11 dynamic), pointer tables `0x80013eb0` / `0x80014a5c` / `0x800c53d4`, and all 4 overlays
    (`END_G.BIN`, `EVENT.BIN`, `RACE.BIN` have 0 callers and 0 atlas runs). Identified save magic strings
    `0x04728` and `0x05098` (`ぶたげ～ＰＳだぞ`) and save ID `0x04580` (`BISLPS-01169BUTA*`), marked `status: "data"`.
    Extracted 283 entries across 8 JSON files in `script/` (275 `todo`, 3 `data`, 5 `empty`). Verified
    `tests.test_extract` (6 tests: bijection, exact byte roundtrip, fresh-extract match, 0 uncovered atlas runs,
    all static callers covered, non-clobber) and `tools/check.py` (11 tests) all pass.
  - Phase 5 (2026-12-22): VWF engine hook and string bank (`asm/text.asm`, `tools/insert.py`, notes in
    `docs/re/engine.md`), Varela Round font in all 19 atlas copies, `--marker` / `--ruler` builds, all scenes and a full
    race boot with them, every ASCII glyph seen in game. 263 strings have a measured pixel budget (`docs/boxes.tsv`,
    proof sheets `work/qa/shots/{menus,saves,race}.png`), checked by `tools/box_gate.py`; `tests/test_insert.py`.
  - Phase 6 (2026-12-22): all 283 strings translated (`batches.py check` 0 problems, `box_gate.py` 0 over); the batch
    review's Critical/Important findings fixed; the 4 story chapters `ok` (`work/qa/story/verdicts`), Minors in
    `docs/polish.md`. Every picture with Japanese lettering redrawn (`tools/gfx.py`, `gfx/plan.py`), including
    `COURSE.AMI` and other copies the survey had missed (`docs/re/graphics.md`); `tests/test_gfx.py` proves that only
    planned pixels change. Seen in the emulator: menus, barn, status, shop, a race from hub to podium, training, ending.
    Review fixes (same day): numeral strokes left on the calendar pages for September to December and on the small
    October/December calendars; `Configuration`; the playtime label in full words (`insert.py` `encode_time`), seen in
    game on the load, save and VS entry screens; `h m s` in the BIOS title ruled as an exception (D10). The whole shipped
    script was re-reviewed as it stands: `review.py all`, all 8 files Approved; story chapters `ok` again.
    `docs/polish.md` was rebuilt from those reports.
  - VS passwords: the 92 kana became 92 distinct signs in the same cells (capitals and digits for hiragana, pink small
    letters and signs for katakana), so a Japanese password must be converted cell by cell (`gfx/plan.py` `keyboard`).
  - Phase 7 (2026-12-22): one-command check complete (`tools/check.py`, 36.3s): runs `unittest` (24 tests, incl. new
    `tests/test_romdiff.py`), `tools/batches.py lint` (283 entries, 0 problems), `tools/box_gate.py` (259 strings,
    0 over), and `qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts` (4 sheets, 0 issues). Copied
    `tools/romdiff.py` from the skill (`--selftest` ok); added `HOOK_ORIG` byte assertions and optional `writes`
    logging to `tools/insert.py`. `tests/test_romdiff.py` verifies all 271 translatable entries written (data entries
    untouched), exact 56-file patch set and sizes, `romdiff.check()` with write logs on `SLPS_011.69` (asm ranges
    derived by assembling onto inverted dummy buffers) and `D/BIN/MAP.BIN`, `.AMI` diffs bounded to planned TIM pixels
    and 19 font atlas copies, no external branch/call/pointer landing inside `0x80029f2c..0x8002a6a8` across EXE and
    all overlays, and `jp_left.py` clean on `SLPS_011.69` (only `save_magic` `0x004728`/`0x005098`), `MAP.BIN`, and
    the commentary/bank range `0x6780-0x74bc`. Rebuilt `build/butagee_en.bin` byte-identical to pre-edit
    (`574,189,056 B`, sha1 `766b81d80455fc0d837ff116c41b1e4371928e07`, 12.2s); smoke passes.
- **Next:** Phase 8: emulator QA tour and `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts` on read-only visual-QA
  verdicts. Not yet seen in game: calendar pages, race record, course records, won-race list, betting hall, Game Over,
  password entry, a race win, Triple Crown, the start/goal signs of the other courses, full credits, and the movies
  (`D/MOV/*.STR`, unwatched).
- **Open bugs:** none.
- **Not verified:** the BIOS memory card title: the console's card screen stays black in PCSX-Redux, so `save_title` and
  `pig_name_bios` are only held to the Japanese cell counts by `insert.py`, never seen. The winning-bet page
  (`0007a0`) and a non-zero prize were not reached; their budgets come from the losing page and the draw coordinates.
- **Not verified:** keyboard input in the PCSX-Redux window. Its default bindings are set, but it only reads keys while
  focused, and Windows refused to give an unattended launch the focus. Headless pad input is what the tools use.
- **Not inspected:** `D/TIM/CHAR.AMI` (396 sheets), the two movies and the 216 voice clips; do it in phase 8 (voiced
  movies need subtitles).
- **Waiting on the user:** two non-blocking questions, defaults in use. The brush crest on the shop's tablecloth and the
  tiny bottle and box labels in the van stay Japanese as scenery: redraw them? Is D10 (BIOS title `h m s`) fine?
