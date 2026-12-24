# Every voice on the disc, and what still has no English

6881 voice clips in `D/AVOI/`. `PLAY` (`0x8001CC14`) has five callers:

| Caller | Voices | English |
|---|---|---|
| `MAP.BIN 0x800C60F0` barn radio | 2023 | subtitles (`radio.md`) |
| `RACE.BIN 0x800DA674` race commentary | 1901 | subtitles (`race-voice.md`) |
| `0x8003A190` pig select: a slogan per pig, table `0x80096AE0` (page * 28 + cursor * 4) | 11 | subtitles, below |
| `0x8003A6E4` pig select: "circle if this is OK, cross if not", voice `0x7FE` | 1 | subtitles, below |
| `0x80034A64` in `0x80034980`: plays the voice requested in `0x800C00B0` | about 110 | see below |

## Pig select subtitles
- `script/select.tsv`, checked by `tools/race_subs.py check`. The race's engine (`race-voice.md`) with a block of its own at
  `0x11B000` of `___DUMMY.DAT`, 0x5000 bytes, loaded to `0x800EE800` by `select_load` in place of the call at `0x80037C48`.
- `select_draw` stands for the scene's only `DrawOTag` (`0x800387B0`), `race_play` for both `PLAY` calls.
- The images go to (704,176)-(808,211), the palette to (704,228): x 704-863, rows 144-239 are blank all through the scene
  and none of its quads reads them. Blank alone is no proof: (832,500) is the empty edge of the spotlight's texture
  ((832,384), 128x128, 4bpp), and a palette there showed as a dotted line under the pig.

## The other requests
In `0x800C00B0`:
- Paddock comments, table `0x80016D04` (11 rows of 4): the spoken form of the 44 texts at `0x80015F80`, which are on screen
  and translated.
- About 70 short lines, fixed numbers: the girl who talks over the title's menus, memory card, config, the barn menu,
  training choice and the feed shop, and the shopkeeper. 1-6 s each. **None** has a subtitle; most say what the menu shows.

Nothing found asks for the other clips, about 2800: a static search of the EXE and the four overlays, not a proof. By their
transcripts (259 were transcribed) they are race lines and radio scenes that were cut or replaced. The 54 voices at
`0x800E6728`, before the race tables, only call out pig names and have no reader.

The sound banks (`D/SND/`) and the two movies hold no speech. `D/MOV/PIG_GAME.STR` has Japanese captions in the picture
(`graphics.md`).
