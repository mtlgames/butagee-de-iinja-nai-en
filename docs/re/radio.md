# Barn radio and its subtitles

Menu "Radio" in the barn plays one episode of a voice-only serial. The original shows no text. Tools: `tools/radio.py`
(programmes, clips, WAV), `tools/asr.py` (transcript), `tools/subs.py` (English -> disc), `asm/subs.asm` (drawing).

## The game's side
- `MAP.BIN` (base `0x800C4980`): `0x800C59A0` picks today's programme (1-0x79), called once per listening at `0x800C58F8`;
  the number is kept at `0x800DD500`. `0x800C5B18` runs the programme for one frame, called at `0x800C592C`.
- Programme: u32 steps in `D/E/BRI.AMI` (loaded at `0x800A2B10`), byte offset per programme at `0x800DD402`, handler per
  opcode at `0x800C49EC`; opcode 0x78 ends it. Handler `0x800C60B8` plays a voice, its only `PLAY` call is `0x800C60F0`.
- `PLAY` = `0x8001CC14(voice, 0)`. Voice -> clip: s16 table `0x8008CF6E`, clip = file * 32 + XA channel + 1 in
  `D/AVOI/V000-V215.STR`. Clip length: s16 table `0x80090532`, in frames.
- While a clip plays `0x80093AFC` = 3 and `0x800B5C74` counts the frames left down to 0. Subtitles use that clock.
- 2023 different clips, 144.6 minutes; three sets of about 40 episodes, plus long programmes without an episode number.

## Subtitles
- Source: `script/radio.tsv` (voice, start, end, jp, en). The build puts one 0x2000-byte block per programme into the disc's
  unused `___DUMMY.DAT` at programme * 0x2000; format in `asm/subs.asm`.
- `sub_load` (for the chooser) loads today's block to `0x800EE800`, `sub_play` (for `PLAY`) notes the voice, `sub_frame`
  (for the step) draws the current cue as sprites from the game's font: four black passes, then white. Packets:
  `0x800F1000`, 0x4000 per frame buffer. The area is zero in every savestate of `work/states/`.
- The code sits in the tail of `asm/text.asm`'s area. Nothing may write inside `0x80017E60-0x8008BC26` (VS mode checksum).
- File lookup bug in the original: the name search at `0x8001886C` runs over 435 names, one too many. The extra one is the
  end marker `"0"`, which sorts before `___DUMMY.DAT`, so asking for that file ran off the table and hung. Patched to 434.
