# "Butagee" de Iinja Nai? English translation

Unofficial English fan translation of **"Butagee" de Iinja Nai?** (「ぶたゲー」でいいんじゃない？; PlayStation,
Shangri-La, 1998): the source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue, story, commentary, feed ads | Translated |
| Menus, items, system messages, memory card prompts | Translated |
| Title screen, calendars, race names, stat sheets, credits (graphics with text) | Translated (redrawn) |
| Barn radio, race commentary, pig select voices (voice only in the original) | English subtitles added; the Japanese was transcribed by machine, so some lines are guesses |
| About 70 short spoken lines in menus and the shop | Left in Japanese, no subtitles |
| VS passwords | Kana replaced by distinct signs; a Japanese password must be converted cell by cell |
| Attract-mode tutorial video (`PIG_GAME.STR`: music only, captions baked into the footage) | Left in Japanese |
| Brush crest on the shop tablecloth, tiny bottle and box labels in the van | Left in Japanese (scenery) |

Known issues: the BIOS memory card title uses `h m s` in the fixed cells (see `docs/decisions.md` D10); see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/butagee-de-iinja-nai-en
cd butagee-de-iinja-nai-en
# copy your dump to: rom/'Butagee' de Iinja Nai (Japan).bin
#   (574,189,056 bytes, SHA-1 1a9ea3c422c286ae5c9fa1b3f275e5829ad913e2; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/butagee_en.bin + .cue
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Shangri-La's and is included only so
the translation can be checked against it. "Butagee" de Iinja Nai? is (c) Shangri-La; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
