# Skill gotchas

- SKILL.md (Step 0.3): the PCSX-Redux QA fork (qa-2) is SDL and ignores posted key messages while its window has no focus, and Windows denies `SetForegroundWindow` to an unattended launch, so "keyboard works in the GUI" can't be confirmed by an agent; `emu.py --selfcheck` proves pad input only.
- SKILL.md (Step 0): a dump name with apostrophes breaks an inline `doctor.py --smoke "<cmd>"`; build the command with `subprocess.list2cmdline` and forward slashes (doctor runs it through `sh`, which eats backslashes) in a small script (`tools/check_setup.py`).
- SKILL.md (Step 0.2): Python 3.12 `unittest discover` exits 5 with no tests, so the one-command check needs one real test before the first commit.
