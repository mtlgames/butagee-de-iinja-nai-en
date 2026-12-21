# Save Layout (`BISLPS-01169BUTA*`, PS1 Memory Card)

Verified against `SLPS_011.69` (`0x80020f60`, `0x800242c0`, `0x8002e498`, `0x80025390`) and in-game save `work/saves/base.mcd`.

## Memory card container (128 KB `.mcd`, 16 × 8 KB frames)
- Directory block 0 (`0x0000..0x1fff`), entry `n` (`1..15`) at `n * 0x80` (`0x80..0x7ff`):
  - `+0x00` `u32`: allocation state (`0x51` = in-use single block, `0xa0` = free)
  - `+0x04` `u32`: file size in bytes (`0x2000` = 8192)
  - `+0x08` `u16`: next block (`0xffff`)
  - `+0x0a` `char[20]`: save ID (`BISLPS-01169BUTA00` etc.)
  - `+0x7f` `u8`: XOR checksum of bytes `+0x00..+0x7e`
- Data block `n` at `n * 0x2000` (slot 1 = `0x2000..0x3fff`):
  - `blk+0x000..0x07f`: PS1 save header (`SC`, icon flag `0x11`, block count `0x01`, Shift-JIS title at `+0x04`, zero-padded)
  - `blk+0x080..0x1ff`: 3 × 128-byte 4bpp icon frames (palette at `+0x060..0x07f`)
  - `blk+0x200..0x6ff`: **direct copy of RAM `0x800c3070..0x800c356f`** (`0x500` bytes; `0x4d4` reported by `0x80020f60`)

## Save struct fields (offset from `blk+0x200` / RAM `0x800c3070`)
| Offset | RAM address | Type | Field | Verified |
|---|---|---|---|---|
| `0x002` | `0x800c3072` | `u8` | Pig character ID (`0..10`) | verified (`0x8002e504`) |
| `0x004` | `0x800c3074` | `u16` | Weight / stat | verified (`0x80067474`, `base.mcd`: 2046) |
| `0x006` | `0x800c3076` | `u16` | Stat | verified (`base.mcd`: 2005) |
| `0x008` | `0x800c3078` | `u16` | Stat (compared to `0x1c1` at `0x800673f8`) | verified (`base.mcd`: 2546) |
| `0x00a..0x012` | `0x800c307a..0x800c3082` | `u16[5]` | Core stats (bone/guts/speed/stamina/MAX; initial 800) | verified (`t_end` shows `骨 800`) |
| `0x20e` | `0x800c327e` | `u16` | Date (`MM*100 + DD`, e.g. `101` = Jan 1, `1222` = Dec 22) | verified (`0x800242d0`, `0x800693f0`) |
| `0x211` | `0x800c3281` | `u8` | Daily turn / action points (initial `3`) | verified (`0x800242dc`) |
| `0x214` | `0x800c3284` | `u8` | Play time: hours | verified (`0x8002e524`) |
| `0x215` | `0x800c3285` | `u8` | Play time: minutes | verified (`0x8002e550`) |
| `0x216` | `0x800c3286` | `u8` | Play time: seconds | verified (`base.mcd`: 26) |
| `0x3f8` | `0x800c3468` | `u32` | Money (`所持金`, initial `2000`) | verified (`0x80024320`, `base.mcd`: 2000) |
| `0x4fe` | `0x800c356e` | `u16` | Game block XOR checksum (XOR of `blk[0x000..0x6fd]`) | verified (`0x8002ff50`/`0x8002ffbc`, `base.mcd`: `0x5a`) |

## Checksum
Two checksums are required on every edit (both updated by `tools/debug/save.py`):
1. **Game block checksum** (`SLPS_011.69` `0x8002fed4` save / `0x8002ffa0` verify): XOR of bytes `blk[0x000..0x6fd]`, stored as `u16` LE at `blk+0x6fe` (`base.mcd` = `0x005a`).
2. **PS1 directory frame XOR**: XOR of directory entry bytes `+0x00..+0x7e`, stored at `+0x7f`.

Verified by editing money and date in `work/saves/rich.mcd` and loading in-game via `scene_states.py --sav-cases`.
