# Skill gotchas

- SKILL.md (Step 0.3): the PCSX-Redux QA fork (qa-2) is SDL and ignores posted key messages while its window has no focus, and Windows denies `SetForegroundWindow` to an unattended launch, so "keyboard works in the GUI" can't be confirmed by an agent; `emu.py --selfcheck` proves pad input only.
- SKILL.md (Step 0): a dump name with apostrophes breaks an inline `doctor.py --smoke "<cmd>"`; build the command with `subprocess.list2cmdline` and forward slashes (doctor runs it through `sh`, which eats backslashes) in a small script (`tools/check_setup.py`).
- SKILL.md (Step 0.2): Python 3.12 `unittest discover` exits 5 with no tests, so the one-command check needs one real test before the first commit.
- `references/emulator-qa.md` (§PCSX-Redux): `Support.File.open(STR_FILE, "READ")` in `stringview.lua` requires an absolute path (a repo-relative path returns empty silently, making `textcover.py` report only organic reads).
- `references/emulator-qa.md` (§Visual QA): `vqa.py` flagged a `⇒` exit arrow as kanji `出口`, ~8 px green margin as overflow, and low-contrast original white-bubble palettes as faint; always verify `vqa.py` issues with zoomed crops and EN|JP pairs before editing.
