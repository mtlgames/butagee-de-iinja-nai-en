# Visual-QA reviewer brief - "Butagee" de Iinja Nai? (SLPS-01169)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png` and read that. Keep every file you write in
  your chunk's own folder: parallel reviewers overwrote each other's helper scripts in a shared one.
- When something looks wrong, open the same id from `tour_jp/` (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 $SKILL/scripts/inkbox.py SHOT.png x,y,w,h`.

## Judge
An `issue` is any of:
- Japanese still visible (except the standing non-bugs below);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- layout a player reported after release, every one passed by sheet reviewers: a cursor or icon covering a letter;
  two choices joined on one line or under one cursor; a page whose first row is blank; text left over from the
  previous entry or screen (a name plate or line end not erased); a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a list whose entries open a detail view (mail, quest, item or card description, log page) with no opened entry
  on the sheet: the tour never showed that box, so nobody has checked it (`issue`: "detail view not toured");
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok` (this game's own rulings and behaviour):
- The title logo (`「ぶたゲー」でいいんじゃない？`) on the title screen and its small copy in the background corner of
  the memory card, config, race-select and VS menus is intentionally kept Japanese per D5 (no official English logo).
- The brush crest on the shop's tablecloth and tiny bottle/box labels in the shop van stay Japanese as background art
  (noted in `docs/status.md`, awaiting owner preference).
- The VS password entry keyboard uses 92 distinct Latin/digit/symbol cells replacing the 92 kana cells (`gfx/plan.py`
  `keyboard`), with capitals/digits for hiragana and small pink letters/symbols for katakana — intentional so passwords
  map 1:1.
- The original disc's own layout quirks (identical in `tour_jp/`), text still typing out, mid-fade/mid-scroll frames,
  a cursor caught mid-blink, or a map/scene still loading after a warp.
- `CERE_01.AMI` cardboard podium `みかん` box label (optional minor scenery).
- On the game's original credits, `STAFF` and staff nicknames are quirky literal jokes (matches `gfx/names.py`).
- Any frame showing `1998 Shangri-La`, `PUSH BUTTON`, `START`, `LOAD`, `VS`, `CONFIG`, `P1/P2/P3/OPEN`, or `NO USE`
  (already English in the original disc).
- Race HUD bottom-left timer digits (`PR` / `CR`) show the same garbled block pattern on both EN and JP in PCSX-Redux.
- On the betting hall screen, the wooden stall sign/banners behind the pair-bet buttons and the old man's shirt emblem
  are background scenery identical in structure to the JP original (and the `1-2..7-8` buttons overlap `Please form a single line`
  just as they overlap the Japanese text in `tour_jp/betting_hall.png`).
- On the load/save memory card screens, tiny empty-slot pixel marks and `0 hours 0 minutes 26 seconds` next to the
  bottom-right bracket match the original game's layout and fixed digit slots (`TIME_DIGITS`).
- `info_record` `vs. Rivals` shows `0   0 %` because the original Japanese displays two separate digits (`0割 0分`, tens
  and ones of percent) drawn by code at fixed screen columns; the `割` cell is blanked and `分` is replaced with `%`.
- `barn_feed` vertical tiny glyph column between `10` and `0` is the game's original unit icon column (identical pixels on JP).
- `info_won` shows an empty Races Won list because the new-game save has 0 races won; the header and frame are checked, and
  race-name strips are checked separately via `tools/gfx.py` and `tests/test_gfx.py`.
- `shop` bottom translucent description box draws over the van's painted `No sneak snacking!` plank exactly as JP draws over `盗み食い厳禁`.
- `barn_calendar`, `barn_main`, `race_flow`, and `vs_menu` white/grey bubble & button text use the game's original low-contrast
  highlight palette (identical on JP); judge legibility relative to the JP twin.
- The top-left hanging calendar in the barn intentionally blanks JP `月` so the dynamic month digit (`1`..`12`) stands alone without Japanese.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
