# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Last build: none (`tools/build.py` comes in phase 3).
- **Done:** Phase 0 (2026-12-21): repo wired, emulator and disc tools fetched, dump hash recorded, original disc boots
  headless, pad input and Lua work, guard hook blocks the `sed -i` canary in session.
- **Next:** recon: extract the disc with `dumpsxiso` (`tools/mkpsxiso/`), file list, text encoding, pointers, graphics-text
  survey, earlier patches. Known so far: pig-raising and pig-racing sim by Shangri-La, 26 Feb 1998, SLPS-01169, Japan only.
  The title logo is Japanese lettering drawn as graphics (D5 applies).
- **Open bugs:** none.
- **Not verified:** keyboard input in the PCSX-Redux window. Its default bindings are set, but it only reads keys while
  focused, and Windows refused to give an unattended launch the focus. Headless pad input is what the tools use.
- **Waiting on the user:** nothing.
