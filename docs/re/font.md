# Font atlas

Verified by disassembling `0x80029f2c` (`SLPS_011.69` file `0x1a72c`), dumping the lookup table at `0x80096180` (file `0x86980`), rendering `D/MAP/BUTACONF.AMI@0x12e20`, and hashing every 4bpp 256×256 TIM across `.AMI` files.

## Format
- **256×256 px, 4bpp + CLUT**, 16×16 cell grid (16 cols × 16 rows = 256 glyph slots).
- **Cute handwritten rounded white glyph style**, transparent index 0.
- Identical pixel data across **all 19 copies** (`sha1(pixels)[:10] == fcd91dc8d7`): the 18 below plus `TLE.AMI@0x5dbdc`:
  - 17 copies loaded at VRAM `(896, 0)`:
    - `D/Z/K_RACE.AMI@0x1d980`
    - `D/MAP/BARN01.AMI` ×11 (`0x55674`, `0x123c84`, `0x1f2294`, `0x2c08a4`, `0x38eeb4`, `0x45d4c4`, `0x52bad4`, `0x5fa0e4`, `0x6c86f4`, `0x796d04`, `0x865314`)
    - `D/MAP/BUTACONF.AMI@0x12e20`
    - `D/MAP/BUTASHOP.AMI@0x71640`
    - `D/MAP/CERE_02.AMI@0xb1630`
    - `D/MAP/MCGRAPH.AMI@0x17850`
    - `D/MAP/PADDOCK.AMI@0x4bac0`
  - 1 copy loaded at VRAM `(640, 0)`:
    - `D/Z/K_MEM.AMI@0x1ac98`
- **All 19 copies are patched identically** by `tools/insert.py`, which stops if it finds another count.

## Character layout (verified)
| Grid range | Shift-JIS code range | Count | Contents |
|---|---|---|---|
| Row 0 col 0 .. Row 5 col 2 | `0x829f..0x82f1` | 83 | Hiragana (`ぁ`..`ん`) |
| Row 5 col 3 .. Row 10 col 9 | `0x8340..0x8396` (skips `0x837f`) | 87 | Katakana (`ァ`..`ヶ`) |
| Row 10 col 10 .. Row 12 col 2 | `0x8260..0x8279` | 26 | Fullwidth uppercase ASCII `Ａ`..`Ｚ` |
| Row 12 col 3 .. Row 15 col 15 | Table at `0x80096180` (file `0x86980`) | 61 | Kanji & symbols (below) |

### Special/kanji lookup table (`0x80096180`, 61 × `u32`, verified)
`白 石 養 豚 場 公 園 ～ 券 売 外 納 屋 餌 状 態 戦 績 日 記 涼 子 髭 爺 一 馬 倍 勝 敗 根 性 骨 気 ％ 賞 金 合 計 副 率 ０ １ ２ ３ ４ ５ ６ ７ ８ ９ ！ ？ ／ ． ＋ － ☆ （ ） ♪ ￥`

## Phase 5 design note
- Since all English text is drawn through `0x80029f2c` and the game uses a custom 16×16 4bpp texture atlas, we can pack a full printable ASCII (and/or proportional VWF) font into the 256×256 atlas across all 18 copies and patch `0x80029f2c` to decode 1-byte ASCII with VWF or half-width (8 px) advance — freeing massive box capacity without shrinking text.
- Note: keep digits/symbols in the atlas matching any dynamic numeric formatting if `0x80029f2c` draws them.
