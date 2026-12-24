# Race commentary and its subtitles

The announcer of every race is voice only. Voices, clips and the clip clock are the barn radio's (`docs/re/radio.md`).
Tools: `tools/race_subs.py` (English -> disc), `asm/race_subs.asm` (drawing), `radio.race_voices()`, `tools/asr.py`.

## The game's side
- `RACE.BIN` (base `0x800C4980`). `0x800D9378` allocates the commentary state (pointer at `0x800BE444`), once for the
  start-gate intro (called from the EXE, `0x80028134`) and once for the race (`0x800C5A78`).
- `0x800D951C` picks what to say and holds the only `PLAY` call, `0x800DA674`. It reads s16 voice tables at
  `0x800E6794-0x800E7908`: 1901 voices, 91 minutes. Most tables have one entry per pig, in this order: Narita Boo, Fuji
  Kinton, Sakura, Mayano Pig, Anarai Roast, Yuri, Bootalion, Ruri-Ruri, Black Porker, Bubble Pork Fellow, Boo Boo Z,
  Strawberry Pinkboo, Let's & Boo, Speed Booy, Twin Turboo, Meiner Boot, Giga Boon, Pikaboo.
- `0x800E6794` = the four grades, `0x800E679C` = the 91 race titles in `gfx/names.py` `RACES` order. Only the intro says
  them, while the same words are on the screen.
- Every layer of the race has its own ordering table; the last `DrawOTag` is `0x800C6970`.
- Heap: `InitHeap(0x800EE000, 0x112000)`, blocks are handed out from the top. All of a race's blocks are allocated before
  its first frame; `0x800EE400-0x8010B000` stays free in single races, more in VS mode.
- `0x800BFF18` = 0 in a single race, 1 in VS mode. The two pack VRAM differently.

## Subtitles
- Source: `script/race.tsv`, same columns as `script/radio.tsv`. `-` = no subtitle (the grades and titles).
- The build appends font, dictionary, texts and cues to the assembled code and stores the block in `___DUMMY.DAT` at
  `0x100000`. `race_load` (in the EXE, `asm/subs.asm`) replaces the `malloc` call at `0x800D9390` and reads it to
  `0x800EE800`. Texts are byte-pair packed: 68 KB with everything, room for 108 KB.
- `race_play` (for `PLAY`) finds the voice's cues. `race_draw` (for the last `DrawOTag`) composes a new line in RAM with
  outlined glyphs, uploads it as four 160x18 images and draws those until the cue ends.
- The race has no font in VRAM. The images go to gaps between the textures: single race, words 24-63 of rows 480-497 on
  the pages at x 704-896; VS, (384,480) (448,480) (640,448) (640,466). In the other mode the same spots hold sprites.
- The images are sent every frame. After the goal some pigs get a pose of 24x32 words at page + 16, row 480
  (`LoadImage` at `0x800CF22C`, `0x800CF238`, once per race frame), which reaches word 40 and so covers part of a tile. The
  GPU queue keeps the order: the game's pose, the pigs, our images, our sprites.

## Testing
Run the same race twice from one state, once with `rs_first` held at 0 (nothing drawn), and compare the shots outside rows
89-126. States must come from the same build: `RACE.BIN` is already in RAM on the VS menu, so an older state jumps to old
addresses and crashes.
