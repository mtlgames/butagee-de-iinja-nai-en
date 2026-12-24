# Brief: subtitles for the barn radio

The barn's radio plays a comedy serial, 連続ラジオドラマ「豚っていいとも」, about fifty short episodes about the game's racing
pigs. You write its English subtitles. Read `glossary.md` first; it is binding.

## Input
One file, `work/radio/tl/<batch>.tsv`: `id`, `ep` (programme), `max`, `jp`, `en`. Rows are in listening order; consecutive
rows with the same clip number (first part of `id`) are one actor speaking. Fill `en` in every row, change nothing else.

`jp` is a machine transcript of the audio. Expect misheard words, above all names and puns: work out what the actor said
from the story and from the sound (洋遁場 is 養豚場, バブルトロフェロー is バブルトンフェロー, 競争協会 is 競走協会). Where it stays
unclear, write the line the scene needs, short, and list its id in your report. Never leave Japanese in `en`.

## Rules
- Spoken, quick, funny English. It is a slapstick sitcom: a joke that lands beats a literal line. Puns on pigs stay puns.
- `max` = characters a viewer can read while the line is spoken. Stay under it; condense. Up to 10 % over is fine in a row
  that must keep a joke. A short row may use up to 12 characters whatever its `max`.
- ASCII only. No line breaks, no speaker names, no stage directions, no brackets. Straight quotes, `...`, `!?`.
- Screams, laughter, oinks: the shortest English spelling (`Waaah!`, `Hahaha!`, `Oink!`), never more than 12 characters.
- `-` (show nothing) for noise, music, and for the transcriber's own inventions over silence: ご視聴ありがとうございました,
  チャンネル登録, 字幕 and the like.
- Same recurring line, same English. Fixed ones:

| JP | EN |
|---|---|
| 連続ラジオドラマ、豚っていいとも | The radio serial "It's Okay to Oink!" |
| 第N回 | Episode N |
| この番組は、PRA豚競走協会の提供でお送りします | This program is brought to you by the PRA, the Pig Racing Association. |
| この番組は…お送りしました | This program was brought to you by the PRA, the Pig Racing Association. |
| 次回連続ラジオドラマ豚っていいともをお楽しみに | Don't miss the next episode of "It's Okay to Oink!" |
| お兄ちゃん (to or about Narita) | big bro |
| 姉さん | Sis |
| 必殺技 | finishing move |
| マキシマムオーバードライブ | Maximum Overdrive |
| 覆面豚 | the Masked Pig |
| 三冠豚 | Triple Crown pig |
| P-1豚 | P-1 pig |
| マヤピー (Mayano Pig) | Maya-P |
| 長距離 | long distance (races) |
| キュピーン and variants | Shwing! |
| ガビーン | Whaaat!? |
| イエース | Yesss! |
| 努力、根性、正義 (も、の星) | Effort! Guts! Justice! (Star of Effort / Guts / Justice) |
| アリブタ記念 | Ariton Memorial |
| 腐れ豚 | rotten swine |
| 涼子お姉さま | Lady Ryoko |

## Voices
- Ryoko Shiraishi: runs the farm; vain, bossy, violent, talks about herself as "the great Ryoko". Her finishing moves have
  absurd long names: keep them absurd (グレートマーベラスアタックリョーコスペシャル = Great Marvelous Attack Ryoko Special).
- Narita Boo: hero pig, 俺; lazy, cocky, whiny when Ryoko is near.
- Sakura: sweet on Narita, wants to be the leader. Fuji Kinton: slow and gentle, 〜なんだな ("..., yep.").
- Black Porker: masked villain, theatrical and pompous. Bubble Pork Fellow: smug rich rival.
- Anarai Roast: 我輩, "According to my analysis", bookish. Ruri-Ruri: little-sister type, cute, clingy, third person ("Ruri-Ruri
  wants...") only where the Japanese does it.
- Kansai speakers (〜や, 〜やで, あかん): breezy street English, contractions, no fixed regional accent.
- The others: judge from the lines and keep each voice steady.

## Report
Under 150 words: ids you could not work out, names or running jokes you had to coin with the English you chose.
