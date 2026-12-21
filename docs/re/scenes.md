# Scene state machine and debug tool addresses

Verified against `SLPS_011.69`, `D/BIN/MAP.BIN`, and live PCSX-Redux runs (`work/states/`).

## Top-level dispatcher (`SLPS_011.69` `0x80021004..0x800214d4`)
- `0x80034ba0`: Title screen (`TLE.AMI` / `TLEM.AMI`).
  - Ready/idle flag: **`0x800bc0ac`** (`u32`, `== 70` / `0x46` when `PUSH BUTTON` is active; `-1` during pig select / transitions).
  - Menu cursor (`0x800bf994`, horizontal): `0` = START, `1` = LOAD, `2` = VS, `3` = CONFIG.
- `0x800b6d60` (`u32`): top-level return from title (`0` = New Game, `2` = VS Mode).
- `0x800b6d64` (`u32`): return value from `0x80029208()` (`0` = `EVENT.BIN`, `1` = `MAP.BIN` race hub, `2` = `0x800539a4`, `3` = soft reset to title, `4` = `END_G.BIN`).
- `0x800b6da0` (`u8`): soft-reset flag (`0x80024800` sets 1, `0x80024814` clears 0, `0x80024824` reads).

## Master scene byte (`0x800c2768`, `u8`)
Loop `0x80029208()` runs while `0x800c2768 < 0x0b`; exiting dispatches via jump table `0x800137f4` (`0x11..0x18`). Setting `0x800be308 = 1` cleanly exits the Barn loop (`0x800695b0`).

| Value | Scene / handler | Status |
|---|---|---|
| `0x00` | Barn active control (`0x8006934c`, `BARN01..07.AMI`) | verified (`work/states/barn.png`) |
| `0x01`..`0x03` | Barn day-transition / calendar flip (`0x800c2768 = 0x02` idle calendar) | verified (`work/states/barn_calendar.png`) |
| `0x04` | System menu (`セーブ / ロード / コンフィグ / パスワード`) | verified (`work/states/barn_system.png`) |
| `0x05` | Config menu (`BUTACONF.AMI`, `0x80034084`) | verified (`work/states/config.png`) |
| `0x06`..`0x07` | Memory card Save (`MCGRAPH.AMI`, `0x8002fa68`) | verified (`work/states/memcard_save.png`) |
| `0x08`..`0x09` | Memory card Load (`MCGRAPH.AMI`, `0x8002fa68`) | verified (`work/states/memcard_load.png`) |
| `0x0a` | Feed Shop (`MAP.BIN` `0x800cbc64`, `BUTASHOP.AMI`) | verified (`work/states/shop.png`) |
| `0x11` | Return to Title (soft reset) | verified (disasm `0x800137f4`) |
| `0x12` | Training minigames (`EVENT.BIN`, `0x8003d92c`); `0x800c4930` = game id `0..8`, `0x800bdb9c` = intensity `0..2` | verified (`work/states/minigame_0..8.png`) |
| `0x13` | Race Select / Racecourse (`MAP.BIN` `0x800d8bf4`, `K_RACE.AMI`) | verified (`work/states/race_select.png`) |
| `0x14` | Racecourse Hub / Odds (`OZZ.AMI`, `PADDOCK.AMI`) | verified (disasm + probe `t_s14`) |
| `0x15`..`0x16` | Race result / ceremony (`CERE_01/02.AMI`, needs race state) | guess (returns to barn when unentered) |
| `0x17` | VS Password display (`0x800539a4`, `PS.AMI`) | verified (`work/states/vs_password.png`) |
| `0x18` | Ending & Credits (`END_G.BIN` `0x800c4aa4`, `ENDING.AMI`) | verified (`work/states/ending.png`) |

## Barn submenu state
- `0x800bff30` (`u32`): Barn submenu switch (`4` = main menu idle, table `0x80015cc8` for `4..37`).
- `0x800be9ac` (`u32`): 3×3 Barn menu cursor (`0..8`, jump table `0x80015d50`: calendar, status, info, train, feed, radio, race, shop, system).
- `0x800be308` (`u32`): Barn loop exit flag.

## Save struct & tools
- Base in RAM: **`0x800c3070`** (`0x4d4` bytes; packed to `blk+0x200..0x6ff` on PS1 memcard). Full field map & checksum: [`tools/debug/save_layout.md`](../../tools/debug/save_layout.md).
- String viewer: `tools/debug/stringview.lua` hooks `0x80029f2c` (`--debugger`), copies any string into scratch RAM `0x801f0000` (below stack `0x801ffff0`), and logs `TEXT <id>`.
