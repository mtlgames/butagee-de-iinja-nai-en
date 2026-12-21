# Text engine and dynamic string tables

Verified against `SLPS_011.69` and `D/BIN/MAP.BIN`.

## Rendering engine (verified)
- **No BIOS kanji font (`Krom2RawAdd` / `B0:51`) is used.**
- Primary draw routine: **`0x80029f2c`** (file `0x1a72c` in `SLPS_011.69`).
  - Signature: `draw_text(char *str, int x, int y, int cols_per_line, int clut_or_slot)` (5th arg at `0x10($sp)`).
  - Callers: **97** direct `jal 0x80029f2c` in `SLPS_011.69` (53 static `$a0`, 22 dynamic), **33** in `D/BIN/MAP.BIN` (11 static `$a0`, 11 dynamic), **0** in `END_G.BIN`, `EVENT.BIN`, `RACE.BIN`.
  - Secondary function `0x8002a2e8` (file `0x1aae8`): shares the same glyph table (`0x80096180`) and logic, **0 direct callers** in EXE or overlays (unused/dead code; verify indirect calls during phase 5).
- **Encoding:** standard **2-byte Shift-JIS (CP932)**, NUL-terminated. No control codes other than `\0` inside `0x80029f2c` (the loop reads 2 bytes unconditionally: `lbu 0($s2), lbu 1($s2), addiu $s2, 2`).
- **Spacing & wrapping:** fixed 16×16 pixel quad drawn via `0x800227c4`; advances `x += 0x12` (18 px) per character; wraps to `x = 0, y += 0x12` every `$a3` characters (`cols_per_line`).
- **Fullwidth space `0x8140`:** skipped without emitting a quad, advances `x += 0x12`.
- **Quirk:** game strings routinely use wave dash `～` (`0x8160`) instead of `ー` (`0x815b`) because `～` is in the custom font atlas and `ー` is not.
- **Note for phase 5 (English font / VWF):** adding 1-byte ASCII support (with half-width or proportional VWF advance) in `0x80029f2c` is straightforward (~20-30 MIPS instructions) and avoids wasting 18 px per letter.

## `SLPS_011.69` text regions (verified via SJIS scan + `xref`)
All offsets are file offsets in `SLPS_011.69` (`RAM = off + 0x8000f800`).

| File range | RAM range | Format | Count / notes |
|---|---|---|---|
| `0x04088..0x0453b` | `0x80013888..0x80013d3b` | NUL-terminated C strings | Memory card check/save/load prompts, `ＳＡＶＥ`, `ＬＯＡＤ` |
| `0x04594..0x045d3` | `0x80013d94..0x80013dd3` | Fixed 62 B | PS1 memcard save block title (`「ぶたゲー」...時間　分　秒（　）`). Note: `0x04580` `BISLPS-01169BUTA*` is the save ID — **do not translate**. |
| `0x045d4..0x046af` | `0x80013dd4..0x80013eaf` | 11 × `0x14` (20 B) | Pig names table #1 (fullwidth-space padded, uses `ー`) |
| `0x04728..0x04738` | `0x80013f28..0x80013f38` | 16 B C string | `ぶたげ～ＰＳだぞ` (save-file magic #1, passed to `0x8002e080` from `0x8002fbc8` — **do not translate**) |
| `0x047e8..0x04894` | `0x80013fe8..0x80014094` | NUL-terminated C strings | System / Config menu (`セ～ブ`, `ロ～ド`, `コンフィグ`, `パスワ～ド`, `サウンド`, `ボタンはいち`, `がめんちょうせい`, `モノラル`, `ステレオ`, button hints) |
| `0x05098..0x050a8` | `0x80014898..0x800148a8` | 16 B C string | `ぶたげ～ＰＳだぞ` (save-file magic #2, passed to `0x8002e080` from `0x80045e58` — **do not translate**) |
| `0x051c8..0x0525b` | `0x800149c8..0x80014a5b` | NUL-terminated C strings | VS Entry UI (`エントリ～`, `グレ～ド`, `　コ～ス`, `レ～スする`, `すべてＯＫ`, `　なし`, `　１豚`..`　４豚`, `　ＯＫ`, `パスワ～ド`, `さくせん`, `ポイントクリア`) |
| `0x052a8..0x053c7` | `0x80014aa8..0x80014bc7` | NUL-terminated C strings | VS Entry status & exit confirmation |
| `0x0543c..0x0587b` | `0x80014c3c..0x8001507b` | NUL-terminated C strings (4-aligned) | VS Mode memory card messages (~24 strings, fullwidth-space padded to 40 B except `0x056a4` `じかん/ふん/びょう` = 30 B) |
| `0x06628..0x0677d` | `0x80015e28..0x80015f7d` | 18 × `0x13` (19 B) | Pig names table #2 (all 18 pigs, uses `～`) |
| `0x06780..0x074bb` | `0x80015f80..0x80016cbb` | 44 × `0x4d` (77 B) | Paddock/race commentary lines (some slots blank) |
| `0x86a74..0x86a92` | `0x80096274..0x80096292` | 30 B | `　　　じかん　　ふん　　びょう` (duplicate #1) |
| `0x87428..0x87446` | `0x80096c28..0x80096c46` | 30 B | `　　　じかん　　ふん　　びょう` (duplicate #2) |
| `0x89cec..0x89dbd` | `0x800994ec..0x800995bd` | 11 × `0x13` (19 B) | Pig names table #3 (11 main pigs, uses `～`) |
| `0x89ebc..0x89f31` | `0x800996bc..0x80099731` | 9 × `0x0d` (13 B) | Barn main menu labels (`日めくり`, `状態`, `じょうほう`, `ちょうきょう`, `餌`, `ラジオ`, `レ～ス`, `とんとん`, `システム`) |
| `0x89fc0..0x8a3df` | `0x800997c0..0x80099bdf` | 32 × `0x21` (33 B) | Feed descriptions (**duplicate copy #1**; copy #2 is in `D/BIN/MAP.BIN`) |

## `D/BIN/MAP.BIN` text regions (verified via SJIS scan + `xref`)
All offsets are file offsets in `MAP.BIN` (`RAM = off + 0x800c4980`).

| File range | RAM range | Format | Count / notes |
|---|---|---|---|
| `0x00278..0x00697` | `0x800c4bf8..0x800c5017` | 32 × `0x21` (33 B) | Feed descriptions (**duplicate copy #2**; entry 0 differs: `えらんでるものをかい．外にでます`) |
| `0x00698..0x006aa` | `0x800c5018..0x800c502a` | NUL-terminated C strings | `かう`, `外にでる` |
| `0x00760..0x007e6` | `0x800c50e0..0x800c5166` | NUL-terminated C strings | Race/betting UI (`０００００`, `レ～スめい`, `けっか`, `かくとく賞金`, `０`, `ぶ～`, `．`, `．．．．あたった！`, `．．．．はずれたぁ`, `－`, `けいひん`, `Ｘ`, `もちぶ～`) |
| `0x00a30..0x00a53` | `0x800c53b0..0x800c53d3` | NUL-terminated C strings | Race hub menu (`　　豚券`, `　レ～ス場`, `　パドック`) |

## Pointer tables & dynamic callers (verified in phase 4)
- **All 97 callers in `SLPS_011.69`** (80 static, 17 dynamic) and **all 33 callers in `MAP.BIN`** (22 static, 11 dynamic) are accounted for:
  - `0x80013eb0`: 11-entry pointer table into `pig_tbl1` (`0x80013dd4..0x80013eaf`), used with `save_title` (`0x80013d94`) at `0x8002e4a0` (PS1 BIOS memory card title).
  - `0x80014a5c`: 15-entry pointer table into VS entry UI strings (`0x800149c8..0x80014a5a`), copied onto the stack at `0x80049630` and drawn by `0x800496cc..0x80049a60`.
  - `0x800c53d4` (`MAP.BIN`): 3-entry pointer table into race hub menu strings (`0x800c53b0..0x800c53d2`), copied onto the stack at `0x800d7438` and drawn by `0x800d750c`.
  - `0x8005eb94`: indexes `barn_menu` (`0x800996bc`, stride `0x0d`).
  - `0x8005ef7c`, `0x8005f100`, `0x8005f4c4`: index `pig_tbl3` (`0x800994ec`, stride `0x13`).
  - `0x8005f018` (`EXE`) and `0x800c8e4c` (`MAP.BIN`): index `feed_desc_barn` (`0x800997c0`, stride `0x21`) and `feed_desc_shop` (`0x800c4bf8`, stride `0x21`).
  - `0x8006ace0`: stack copy of `pig_tbl2` (`0x80015e28`, stride `0x13`).
  - `0x8006adac`: indexes `commentary` (`0x80015f80`, stride `0x4d`).
  - `0x800cdbd0`, `0x800ce350`, `0x800ce3cc`, `0x800ce4c0`, `0x800ce5d0`, `0x800ce698`, `0x800ce714`, `0x800ce7c8`: runtime numeric strings from `0x800cd8d0`/`0x800cd9a4` (integer → fullwidth Shift-JIS digits); `0x800cdc14` draws BSS buffer at `0x800de61c` (stride `0x0b`).
- **Full overlay sweep:** `END_G.BIN`, `EVENT.BIN`, and `RACE.BIN` have **0** `0x80029f2c` callers, **0** `0x8002a2e8` callers, and **0** runs of ≥2 font-atlas characters (`tests/test_extract.py`).
- **Save ID / magic strings (`status: "data"`):** `0x04580` (`BISLPS-01169BUTA*`), `0x04728` and `0x05098` (both `ぶたげ～ＰＳだぞ`, passed to `0x8002e080`).

## Open questions (verify in phase 5)
- Check if `0x04594` (PS1 BIOS save block title) and `0x045d4` (`pig_tbl1`) should use fullwidth ASCII or remain Shift-JIS in the BIOS memory card manager.
- Verify `0x8002a2e8` (0 direct callers, 0 raw word pointers) is dead code during phase 5.
