# Translator brief - "Butagee" de Iinja Nai? (PlayStation, 1998)

You translate part of the Japanese script of "Butagee" de Iinja Nai? into English for a fan patch. It is a pig-racing
parody of horse-racing management games: light comedy; Ryoko raises, trains, races and bets on one pig.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - character voices and approved example pairs. Match this voice.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table in `glossary.md` if you need more).
3. `docs/synopsis.md` - plot, routes, who is who and the late reveals. Don't give a reveal away early; keep early lines consistent with what comes later.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese` - form is dlg | choice | menu | name | narration; ` / ` separates
the lines of one box (translate the box as one utterance); limit is the soft length target. Lines are in story order:
use neighbours for context. Some lines are fragments of one sentence split by effects - make the pieces read in sequence.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order (or `<batch>.out.json`, `{"id": "English"}`). Plain ASCII: straight
quotes, `...`, `--`. Write `\n` only where a break must fall (rare).

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run a long line with `python -X utf8 tools/batches.py fit "text\nmore"`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible. JP register markers carry voice and must turn into English devices, not vanish:
  old men's じゃ/のう/わし ("eh?", "my boy", "back in my day"), rough men's ぜ/ねぇ/っス ("ain't", "ya", "dammit",
  clipped grammar), feminine かしら/わよ/のね ("I wonder...", "you know", "dear"), whines and drawls (〜ぅ/なぁ:
  "but Mooom", stretched words). A line any speaker could have said is a mistake.
- Use names and terms exactly as in the glossary. Never abbreviate to fit (the only exceptions are in the glossary). If a line can't fit the limit without
  losing meaning, keep the meaning and report it as `LONG: id`.
- Honorifics: kept, hyphenated (-san). Name order: Western. Punctuation: 「」 -> "...", ．．． -> `...`, ！？ -> `!?`,
  ～ used as a long vowel -> dropped.
- Placeholders and control codes: copy every one; singular-safe pronouns and no a/an right before a name variable.
- Mistakes from earlier reviews: a sentence split over two or three row entries whose last row was left blank
  (`exe_0041f8` + `exe_00421c`: translate the rows together, no row empty); a glossary term in lower case (Pig Ticket);
  a word shortened although its box had room (Config).

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
