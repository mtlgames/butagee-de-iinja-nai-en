# Graphics-text survey (Phase 1)

> **Phase 6: every row below is redrawn in English** by `tools/gfx.py` (engine) + `gfx/plan.py` (what goes where) +
> `gfx/names.py` (names), at build time, in the pictures' own palettes. Compare: `python -X utf8 tools/gfx.py D/S/SH.AMI
> --only 0-30`. Kept Japanese: the title logo (D5; `TLE.AMI` #3 #5 #6 and its small copy on the menu backgrounds) and
> the brush crest on the shop's tablecloth.
>
> Rows this survey missed, found and redrawn in phase 6: `D/TIM/COURSE.AMI` (7272 TIMs, 177 distinct: the race HUD
> `とっぷ`/`びり`, stamina and guts labels, cameras, prize table, course record, 18 pig names, Game Over, start and goal
> signs; `plan.track()` + `every_copy()`), `D/E/TLE.AMI` #23 #25 (Key Config, empty slot), `D/MAP/BARN01.AMI` #0-#7 of
> all 11 blocks (barn background, calendar corner) and `D/K/CEREM.AMI` (11 blocks of 8, not one). `CHAR.AMI` is 396
> sheets of one size and was only counted; `CHAR_V.AMI` was looked at: pig sprites, no text.
> The movies (`D/MOV/*.STR`) are still unwatched.
>
> Missed until human QA report 001 (2026-12-24): `D/E/SLE.AMI` #0-#9, #11 (`128×32` 8bpp), the 11 pig names shown
> after you confirm a pig on the select screen. `disc.md` called the file non-TIM, so nobody rendered it. A sweep that
> day of every other archive found no further file with TIMs that this survey or `gfx/plan.py` doesn't name.

Every tile/TIM-drawn Japanese element found by inspecting all `.AMI` archives in `work/disc_orig/`. Most files are uncompressed back-to-back PS1 TIMs (`tag=0x10`); sizes and indices below are **verified** from the rendered contact sheets in `work/qa/survey/` and `work/qa/survey2/`.

> [!IMPORTANT]
> Several asset classes appear in **3–4 separate copies** (plus 11 copies inside `BARN01.AMI` and 27 copies inside `D/E/*_{0,1,2}.AMI`). Redraw through a single generator (`tools/gfx.py` in phase 6) that writes **all** copies together so no screen stays Japanese.

## Multi-copy sets

### 1. Custom 16×16 font atlas (18 copies, identical pixels `fcd91dc8d7`)
- `256×256`, 4bpp, 16×16 cells. See [font.md](font.md) for full list of 18 locations (`17×` VRAM `(896,0)`, `1×` VRAM `(640,0)`).

### 2. 91 race name strips / banners (4 sets)
| File | Indices | Format | Notes |
|---|---|---|---|
| `D/MAP/BARN03.AMI` | `#0..#90` (91) | `152×16` 4bpp | `P1`/`P2`/`P3` + name (race menu) |
| `D/S/SH.AMI` | `#0..#89`, `#92` (91) | `128×16` 4bpp | `P1`/`P2`/`P3` + name (won-race list); `#90` header `取得レース一覧`, `#91` hint |
| `D/TIM/RACE_TIT.AMI` | `#0..#90` (91, stride `0x3800`) | `256×48` 8bpp | Full race title banners |
| `D/MAP/CERE_02.AMI` | `#52..#142` (91) | `160×32` 4bpp | Ceremony race name banners |

### 3. 30 feed item name strips (4 sets)
| File | Indices | Format | Notes |
|---|---|---|---|
| `D/MAP/BARN01.AMI` | `#116..#145` (×11 blocks!) | `120×16` 4bpp | Barn feed list (`149/150` TIMs identical across all 11 blocks) |
| `D/MAP/BUTASHOP.AMI` | `#52..#81` (30) | `120×16` 4bpp | Shop feed list (`#83` is `もちぶ～ / 合計 / すべてOK`) |
| `D/MAP/OZZ.AMI` | `#9..#38` (30) | `128×24` 4bpp | Odds/betting prize list |
| `D/MAP/CERE_02.AMI` | `#9..#39` (30; `#36` check) | `108×24` 4bpp | Ceremony prize names |

### 4. Minigame stat-up label sheet (38 copies total)
- `128×192`, 4bpp: `ほね`, `こんじょう`, `スピード`, `スタミナ`, `スタミナMAX`, `まんぷく度`, `up!`, `down!`.
- Locations: all 27 minigame files (`D/E/{BEN,BOX,BUN,DASH,FRI,HURD,KON,SWIM,TILE}_{0,1,2}.AMI`) + all 11 blocks of `D/MAP/BARN01.AMI` (`#40`).

### 5. Game Over banner (`げーむおーばー`, 2 copies)
- `D/S/SO.AMI` `#15` (`256×64` 8bpp `@0xa3b40`)
- `D/MAP/BARN04.AMI` `#5` (`256×64` 8bpp `@0x4f300`)

## Per-file survey

| File | Japanese elements | Status / notes |
|---|---|---|
| `D/E/TLE.AMI` | `#3,#5,#6` title logo (`「ぶたゲー」でいいんじゃない？`, 320×128 8bpp). `#0` `1998 Shangri-La`, `#1` `CONFIG`, `#2` `VS`, `#4` `LOAD`, `#7` `PUSH BUTTON`, `#15` `START` already English. | Per D5: no official English logo exists — verify in phase 6 whether to keep logo Japanese or redraw; rest already English. |
| `D/E/{BEN,BOX,BUN,DASH,FRI,HURD,KON,SWIM,TILE}_{0,1,2}.AMI` | 9 minigame title banners (`256×32` 4bpp: `ベンチプレス`, `ボクシング`, `バンジージャンプ`, `ダッシュ`, `フリスビー`, `ハードル`, `おもいコンダラ`, `すいえい`, `かわらわり` — English subtitle already present under JP) + stat-up sheet (`128×192` 4bpp). | Redraw JP banners & stat-up sheet (27 files). |
| `D/S/PS.AMI` | `#0` header, `#1` katakana keyboard, `#5` WARNING box, `#6` VS password header, `#8` hiragana keyboard, `#9` `← → BS END`, `#11` quit prompt. | Password entry screen. |
| `D/S/SH.AMI` | `#0..#89,#92` 91 race strips, `#90` `取得レース一覧` frame, `#91` `左右のページ決定…` hint. | Won-race list. |
| `D/S/CR.AMI` | `#2..#37` 18 pig names × 2 colors (`128×24` 4bpp), `#38..#43` 6 racecourse names (`128×24` 4bpp), `#44` `コースレコード` frame. `#45..#47` `P1`, `P2`, `P3,OPEN` already English. | Course records. |
| `D/S/SO.AMI` | `#15` `げーむおーばー`, `#17` `お金がたりません。`, `#19` `買い戻しますか？ (はい／いいえ)`. | Game over / buy-back screen. `#16` is a blank grey panel. |
| `D/S/ENDING.AMI` | 4-byte prefix `62 0d 0a 1a` then 28 TIMs: `#16..#23` credits, race lists, stat labels, character & pig names (`192×256` 4bpp), `#25` save-for-VS prompt (`192×256` 4bpp). | Ending / credits (translate per D3). |
| `D/K/CEREM.AMI` | `#0..#4` Triple Crown banners (`256×64` 4bpp: `ピューピュー/カチカチ/モリモリ/メラメラ/デタデタ 三冠達成!`). | Rest are pig trophy stills (`#5..#87`, no text). |
| `D/MAP/BARN01.AMI` | 11 identical blocks (`#0..#149`, only `#148` pig sprite differs): `#8` `所持金`, `#17` `ご使用中`, `#18` `いく/いかない`, `#19..#30` sex/temperament/affection labels, `#32` font copy, `#40` stat-up sheet, `#42` menu strip (`カレンダー/戦績/コースレコード/取得レース一覧`), `#80..#85` radio ratings (`出番無し`..`超すごい`), `#116..#145` 30 feed strips, `#146` `ねんね/ちゅうけい` banner. | Patch all 11 blocks together. |
| `D/MAP/BARN02.AMI` | `#0..#3` barn BG (4 seasons, `更衣室` sign, `りんご` vending machine — same BG in `BARN07.AMI` `#0..#3`), `#4..#15` 12 monthly calendar screens (`320×240` 8bpp, `1月..12月` + `日月火水木金土` + race markers). | Calendar & barn signs. |
| `D/MAP/BARN03.AMI` | `#0..#89` 90 race name strips (`152×16` 4bpp). | See multi-copy #2. `#90` `open` already English. |
| `D/MAP/BARN04.AMI` | `#0` status screen (`性別/気性/体重/満腹度/骨/根性/スピード/スタミナ/MAX`), `#1` race record card (`PI/PII/PIII/オープン/合計/対ライバル/勝/敗/獲得賞金/ぶ～`), `#5` `げーむおーばー`, `#6` `調教メニュー` (9 minigame names), `#7` intensity (`ぶたなり/それなり/めいっぱい`). | Status, record & training menus. |
| `D/MAP/BARN07.AMI` | `#0..#3` barn BG (same `更衣室`/`りんご` as `BARN02.AMI`), `#4..#7` seasonal calendar corner icon (`月`). | Changing room / calendar. |
| `D/MAP/BUTACONF.AMI` | `#0` BG w/ title logo corner, `#1` font copy, `#6` `KEY CONFIG` panel (`けってい/キャンセル/メニュー/めくり/デフォルト/やめる/これでOK` + prompt). | Key config screen. |
| `D/MAP/BUTASHOP.AMI` | `#0..#10` shop van signs (`貧乏の味方 格安331`, `健康的 娘`, `⇒ 出口`, `盗み食い厳禁`, `ぶた～い最高!` — confirmed in-game via `work/states/shop.png`), `#15` font copy, `#52..#81` 30 feed strips, `#83` `もちぶ～/合計/すべてOK`. | Feed shop. |
| `D/MAP/CERE_01.AMI` | `#0..#3` cardboard podium (`みかん` box label, optional/minor). | `#4..#15` wooden/silver/gold podiums (no JP text). |
| `D/MAP/CERE_02.AMI` | `#1..#4` `優勝/2位/3位/着外`, `#5..#8` `1着/2着/3着/着外`, `#9..#39` 30 feed strips, `#52..#141` 90 race banners. | `#142` `OPEN` already English; `#143..#156` are palette strips. |
| `D/MAP/MCGRAPH.AMI` | `#0` BG w/ title logo corner, `#13` `空` badge, `#14` `NO USE` (already EN), `#15` font copy. | Memory card select screen. |
| `D/MAP/OZZ.AMI` | `#0` betting screen (`ひいふうに入れてください` + labels), `#9..#38` 30 feed prize strips. | Betting / odds screen. |
| `D/MAP/PADDOCK.AMI` | `#5` font copy; rest are paddock BG & pig walk sprites (no JP text). | Font copy only. |
| `D/Z/K_MEM.AMI` | `#2` `コース選択`, `#4` `対戦モード`, `#6` `グレードセレクト`, `#9` `総合ポイント`, `#10` BG w/ logo corner, `#15` font copy (`640,0`), `#19` `空空` (`#18` `NO USE` already English), `#23..#28` 6 racecourse names, `#39` strategy box. | VS mode menus. |
| `D/Z/K_RACE.AMI` | `#12` strategy box, `#13` `レースを選択してください / レース場から出る`, `#14` BG w/ logo corner, `#15` font copy, `#18` `短距離/中距離/長距離`, `#19` `決定/戻る`. | Race select menu. |
| `D/Z/K_{HARU,NATU,AKI,FUYU}.AMI` | 6 racecourse hub BGs × 4 seasons = 24 TIMs (`競豚場` signs, names in `gfx/names.py` `COURSES`, `豚券`, `padock`). | Fix `padock` → `Paddock` too. |

## Verified non-text / movie findings (phase 8)
- `D/TIM/CHAR.AMI` (92 MB, 396 × `1280×256` 4bpp TIMs): only 12 unique pixel blocks repeated across 33 palette swaps;
  pure pig sprite sheets, no text (`work/qa/char_check/uniq_sheet.png`).
- `D/TIM/CHAR_V.AMI` (1.6 MB): pig sprites only, no text.
- `D/MAP/BARN05.AMI`, `D/MAP/BARN06.AMI`, `D/E/SLEM.AMI`, `D/E/TLEM.AMI`, `D/Z/K_BUTA.AMI`, `D/Z/K_RUN.AMI`: pig sprites only.
- `D/MOV/SLGMOVIE.STR` (4.9 MB, 2119 sectors, 15 fps MDEC + XA): spinning Shangri-La logo and chime audio only; no speech, no Japanese text.
- `D/MOV/PIG_GAME.STR` (21.4 MB, 9161 sectors, 15 fps MDEC + XA): attract-mode tutorial video with **music only (no speech)** and **baked-in Japanese captions over original Japanese UI footage** (barn, feed blending, training, race, game over/buy-back). Left untranslated pending owner ruling (re-encoding embeds game footage in the xdelta patch and triggers `patchaudit.py`).
- `D/AVOI/V000.STR..V215.STR`: 216 XA voice clips (audio only; no on-screen subtitles in the game).
