# "Butagee" de Iinja Nai? (PlayStation, SLPS-01169) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: its SKILL.md); `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Build:    `python -X utf8 tools/build.py` -> build/butagee_en.bin + .cue (written in phase 3; must call `tools/check_rom.py` first)
- Check:    `python -X utf8 tools/check.py` (tests + lint; the pre-commit hook runs this)
- Boxes:    `python -X utf8 tools/box_gate.py` (every English line against `docs/boxes.tsv`; `en` notation: `tools/insert.py`; engine: `docs/re/engine.md`)
- Graphics: `python -X utf8 tools/gfx.py [D/S/SH.AMI ..] [--only 0-30]` (JP beside EN in `work/gfx/`; edit `gfx/plan.py`, `gfx/names.py`; `build.py` applies it)
- Radio:    `python -X utf8 tools/subs.py check` (subtitles of the barn radio, `script/radio.tsv`; `docs/re/radio.md`, `docs/radio-brief.md`); `tools/race_subs.py check` for the race commentary and pig select (`script/race.tsv`, `script/select.tsv`; `docs/re/race-voice.md`, `docs/re/voices.md`)
- Text QA:  `python -X utf8 tools/batches.py check`; `python -X utf8 tools/review.py story` (run `batches.py chapters` first)
- Shots:    `python -X utf8 tools/debug/shots.py SHEET.png CUE SCENE[:ROUTE]...` (parallel warps onto one sheet; `build.py --marker` / `--ruler` for QA builds)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/butagee_en.cue --out work/qa/smoke --frames 2600 --smoke` (until a build exists, use the original: `"rom/'Butagee' de Iinja Nai (Japan).cue"`)
- Setup:    `python -X utf8 tools/check_setup.py` (doctor + smoke on the original disc)
- Warp:     `tools/debug/warp.lua`, `tools/debug/scenes.tsv` (22 scenes + `work/saves/*.mcd` via `scene_states.py regen`; `tools/debug/stringview.lua` for in-box string viewer; `tools/debug/save.py` save editor)
- Release:  `python -X utf8 tools/release.py --version X.Y` (written in phase 9; xdelta vs the .bin; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"`

## Paths
- Original disc: `rom/'Butagee' de Iinja Nai (Japan).bin/.cue` (gitignored; one MODE2/2352 track; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). The name holds apostrophes and spaces: double-quote it in shells.
- Tools (gitignored, this repo's own copies, from the skill's `fetch_emu.py` except pcsx; version and URL in each `SOURCE.txt`): `tools/pcsx/` PCSX-Redux upstream nightly 1047, unzipped by hand (not the qa-2 fork: Defender blocks it, D12), BIOS `tools/bios/scph5500.bin` (`psx-bios`), `tools/mkpsxiso/` v2.30, `tools/armips/` v0.11.0, `tools/xdelta3/` v3.1.0.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: the plugin's agent types (`translate-retro-game:<type>`), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose. Independent reviews: the skill's `scripts/review_agent.py` with `antigravity:gemini-helium-high`.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Boot: Shangri-La logo, then the title ("PUSH BUTTON") is up by about frame 2400; press Start from frame 2600.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
