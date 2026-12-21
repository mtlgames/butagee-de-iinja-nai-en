# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/ascii.png` | Varela Round, https://github.com/alefalefalef/Varela-Round-Hebrew/ | OFL 1.1 (`fonts/OFL-VarelaRound.txt`) | yes, as rendered glyphs | all in-game text (VWF) | rendered at 12 px by `tools/font.py` |
| `fonts/Fredoka.ttf` | Fredoka variable (weight, width), Google Fonts | OFL 1.1 (`fonts/OFL-Fredoka.txt`) | yes, as rendered glyphs | all lettering in pictures (`tools/gfx.py`) | none |
