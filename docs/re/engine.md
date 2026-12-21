# English text engine (`asm/text.asm`, `tools/insert.py`)

All verified in the emulator unless marked. Font: `tools/font.py`, `fonts/ascii.png`. Budgets: `docs/boxes.tsv`.

## Hook
`0x80029f2c` (the only text routine) and the dead twin after it are replaced, up to `0x8002a6a8`; hook, width table and
string bank all live in that area (armips fails if it overflows; bank offsets are 14-bit).

| Byte | Meaning |
|---|---|
| `00` | end |
| `01 hi lo` | continue in the string bank at `(hi & 7f) << 7 \| (lo & 7f)`, then return here |
| `02 x` | pen to `x` px from the string's x (`{x:NN}`; `{c:NN}` in `en` centres a line and becomes this) |
| `0a` | newline, 18 px |
| `20`-`7f` | proportional ASCII, font cells 0-95 |
| `81xx`+ | Shift-JIS, 18 px cells: digits the game builds and symbols. Kana whose cell the ASCII took draws as Latin letters |

A string longer than its slot goes to the bank, and the slot holds the 3-byte reference: no pointer changes.

## Traps
- **VS mode checksums the code** (`0x80017e60`-`0x8008bc26`) on entry and every frame and hangs on a change. The hook's
  ring position therefore lives in entry 0 of the kanji table (`0x80096180`), not in the code.
- **Quads:** the game gives each of 35 slots n quads x 2 buffers and touches only the first half. The hook uses quad 0 as
  the style template and the upper halves as one shared ring, so a long line can't run out.
- **Pig names** are centred by the game from `strlen`; six calls (`0x8005eee8`...`0x8005f450`) go to `name_len0` /
  `name_centre`. They read the slot itself, so a name must fit in 18 bytes (`insert.py` refuses more).
- **Playtime label:** the game pokes fullwidth digits at fixed byte offsets (`TIME_DIGITS`), 6 and 4 bytes apart. The
  words between them are bank references that start and end with `{x:NN}` (`insert.py` `encode_time`), so they can be
  any length. The BIOS save title has fixed digits too (`TITLE_DIGITS`), but the console draws it: no references.
- **Yes/No rows:** the highlight is a fixed rectangle, so both words need `{x:NN}` under it.
- **Paddock tables** are copied to the stack in fixed 19 and 77 byte rows; bank references survive the copy.
- **BIOS save title and names:** drawn by the console's memory card screen, fullwidth only, same cell count as the
  Japanese (enforced by `encode_bios`). Not seen: the BIOS shell stays black in PCSX-Redux, with and without a disc.
- The post-race hang in headless runs is the emulator (it happens on the original disc); `warp.lua` works around it.

## Measuring boxes
`build.py --marker` shows each string's file offset, `--ruler` fills each budget exactly. Gate: `tools/box_gate.py`.
The three proof sheets (`R` = the race route below):

```
python -X utf8 tools/build.py --ruler --out-bin build/ruler.bin --out-cue build/ruler.cue
python -X utf8 tools/debug/shots.py work/qa/shots/menus.png build/ruler.cue barn "barn:250_-;8_right;40_-;8_down;40_-;8_circle;200_-" "barn:250_-;8_right;40_-;8_circle;300_-" "shop:100_-;8_circle;120_-" shop "shop:100_-;8_right;60_-" config "config:8_circle;150_-" "config:8_down;20_-;8_down;20_-;8_circle;150_-" --cols 3
VS="8_circle;200_-;8_circle;200_-;8_circle;200_-;8_circle;150_-;8_left;40_-;8_circle;300_-;8_cross;200_-;8_cross;200_-"
python -X utf8 tools/debug/shots.py work/qa/shots/saves.png build/ruler.cue memcard_load "memcard_load:8_circle;200_-" vs_menu "vs_menu:8_circle;200_-" "vs_menu:$VS" "vs_menu:8_circle;200_-;8_circle;200_-;8_circle;300_-" "vs_menu:8_circle;200_-;8_circle;200_-;8_circle;200_-;8_circle;150_-" "vs_menu:$VS;8_circle;300_-" "vs_menu:$VS;8_circle;300_-;8_cross;200_-" --sav work/saves/base.mcd --cols 3
P="8_circle;242_-;8_circle;242_-;8_circle;242_-;8_circle;242_-;8_circle;242_-;8_circle;242_-"
R="race_select:8_down;40_-;8_circle;100_-;8_left;40_-;8_circle;600_-;8_left;90_-;8_circle;600_-;8_circle;60_-;8_up;60_-;8_circle;60_-;8_cross;700_-;8_right;90_-;$P;$P;$P;8_circle;242_-;1500_-;8_circle;500_-;8_circle;500_-;8_circle;400_-"
python -X utf8 tools/debug/shots.py work/qa/shots/race.png build/ruler.cue "$R" --shots 5000,5420,7100,7520,14300,14460,14500,14540,14760 --cols 3
```
