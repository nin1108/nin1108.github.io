# 人の一生

ピクトグラムの人物で、ひとりの一生を描く無言の横動画。1920x1080 / 30fps / 約 5 分 11 秒。

同じ出来事が、立場を変えてくり返される構成にしている。

| くり返すもの | 1 回目 | 2 回目以降 |
|---|---|---|
| 病院の廊下を歩き回る | 父 (0 歳) | 自分 (31 歳) |
| 指をにぎる手 | 生まれた自分 | 娘 → 父の最期 → 自分の最期 |
| つないだ手がはなれる | 入学 (6 歳) | 娘の入学 (37 歳) |
| 閉まるドアとおにぎり | 反抗期 (14 歳) | 娘の反抗期 (45 歳) |
| 駅の見送り | 上京 (18 歳) | 娘の旅立ち (55 歳) |
| 青い傘 | 雨の日に渡す (15 歳) | 再会 (26 歳) → 葬儀 (48 歳) → 白い道 |
| 庭の桜 | 苗木 | 大木、そして新しい苗木 |

- `film.py` … 場面の並びと書き出し / `scenes1.py`, `scenes2.py` … 各場面 / `base.py` … 人物・小道具 / `sound.py` … 音の配置
- `../../picto-shorts/lib/` と `../../picto-shorts/neko/` (黒ネコ) の部品を使う

## 音源とフォント

音源は各サイトが再配布を禁止しているため、このリポジトリには入れていない。`sound.py` を動かすときは、下のサイトから入手して `ISSHO_AUDIO` のフォルダの `bgm/` と `sfx/` に置く。

- 音楽: [甘茶の音楽工房](https://amachamusic.chagasi.com/) … 春の輝き、陽だまり、初恋のため息、青春の日々、明日へ続く空、放課後の夕空、移りゆく時代、懐かしい笑顔
- 効果音: [無料効果音で遊ぼう！ (小森平)](https://taira-komori.net/) … `sound.py` の `sp_` / `pk_` が付かない名前 (サイトのファイル名と同じ)
- 効果音: [ポケットサウンド](https://pocket-se.info/) … `pk_` の付く名前 (**クレジット表記が必須**)
- 効果音: [Springin' Sound Stock](https://www.springin.org/sound-stock/) … `sp_` の付く名前
- フォント: [Zen Maru Gothic](https://fonts.google.com/specimen/Zen+Maru+Gothic) (SIL OFL 1.1) … `ISSHO_FONTS` のフォルダに `ZenMaru5.ttf` (Medium) と `ZenMaru7.ttf` (Bold)

注意: 甘茶の音楽工房と Springin' Sound Stock は、素材を使った動画を YouTube の Content ID に登録することを禁止している。

## 概要欄に書くクレジット

```
音楽：甘茶の音楽工房 https://amachamusic.chagasi.com/
効果音：ポケットサウンド – https://pocket-se.info/
効果音：無料効果音で遊ぼう！ https://taira-komori.net/
効果音：Springin’ Sound Stock https://www.springin.org/sound-stock/
```
