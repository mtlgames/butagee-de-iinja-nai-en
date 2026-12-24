# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 come from the owner's standing answers for harness runs.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-21 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-21 | Romanization source for names | official art, earlier patch, Hepburn | Official English where it exists, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-21 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-21 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first, abbreviate only as a flagged last resort |
| D5 | 2026-12-21 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards). Keep the original Japanese logo only if it has no official English version |
| D6 | 2026-12-21 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking |
| D7 | 2026-12-21 | Existing saves or savestates | - | None provided: build the debug tool |
| D8 | 2026-12-21 | Review agent | claude, codex, opencode, antigravity | `antigravity:gemini-helium-high` |
| D9 | 2026-12-21 | Publishing | - | Never `gh release create`, never change the repo's visibility. The run ends at a built and verified release zip (release half replaced by D16) |
| D10 | 2026-12-22 | BIOS memory card title (`exe_004594`): `h` `m` `s`, no quotes around Butagee | full words, colons, h/m/s | Agent's call under D4 (last resort), open to the user: the console draws this line, 31 fullwidth cells with digits the game writes at fixed cells. There is one cell for "minutes" and one for "seconds"; colons read badly with the game's blank-padded digits (`0: 5:26`). Quotes need 2 more cells, but the 9-cell pig name starts right after "Butagee ". Every in-game playtime label says hours / minutes / seconds in full |
| D11 | 2026-12-22 | Polish list (`docs/polish.md`) | apply all, apply none | All Minor wording suggestions triaged and ticked as kept: shipped lines were reviewed twice (phase 6) and are clear and in glossary; alternatives are taste, not errors. Agent call, open to the user |
| D12 | 2026-12-24 | Emulator build | upstream nightly 1047, user clears qa-2 in Defender, stop | User's call: upstream PCSX-Redux nightly 1047. Windows Defender quarantined qa-2's `pcsx-redux.exe` on 2026-12-22 (sibling repos record `Trojan:Script/Wacatac.C!ml`); cause not established. Slower; Lua hooks need `--debugger`. Don't restore or refetch qa-2 unless the user clears it |
| D13 | 2026-12-24 | Barn radio (voice only in the original) | - | User's call (Human QA report 002): add English subtitles with a new render engine. Agent's calls, open to the user: serial title "It's Okay to Oink!", white letters with a black outline at the bottom of the barn screen, always on; Japanese transcribed by machine (Whisper large-v3), so misheard lines are possible |
| D14 | 2026-12-25 | Race commentary (voice only in the original) | - | User's call (Human QA report 003): subtitle it too. Agent's calls, open to the user: two lines under the stamina bar, always on; none while the start-gate intro reads out the grade and title already on the screen; long pig names shortened (Bubble, Pinkboo ...) where the line goes by too fast; Japanese transcribed by machine like D13 |
| D15 | 2026-12-25 | Other voices without text | subtitle pig select; also the 70 or so menu and shop lines; leave all | User's call: pig select only (11 slogans, 1 prompt). The menu and shop voices stay without subtitles: they mostly say what the menu shows |
| D16 | 2026-12-25 | Publishing v1.0 | - | User's call: "prepare release, publish then clean up". Replaces the release half of D9: the agent pushes `main` and runs `gh release create` for v1.0. The visibility half of D9 stands: the repo is private until the user changes it |
