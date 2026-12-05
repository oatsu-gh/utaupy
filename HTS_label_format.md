# HTS フルコンテキストラベル（歌声合成用）の仕様

HMM 歌声合成（Sinsy / HTS）で使われるコンテキスト依存ラベル（フルコンテキストラベル）の書式と、各パラメータの意味をまとめた資料です。

## 参考文献

本書の書式と各パラメータの英語定義は、次の資料に基づきます。

- [1] HTS Working Group, "An example of context-dependent label format for HMM-based singing voice synthesis," December 25, 2015.
  - hts-nit-song070-f001 に同梱されていたもの。

---

## 1. ラベルファイルの全体像

ラベルファイルは 1 行が 1 音素です。各行は次の形をしています。

```
<開始時刻> <終了時刻> <フルコンテキスト>
```

- 開始時刻・終了時刻の単位は 100 ns（HTK 形式。10,000,000 = 1 秒）です。
- 時刻を書かず、フルコンテキストだけを書く場合もあります。
- フルコンテキストは、音素（p）、音節（a, b, c）、ノート（d, e, f）、フレーズ（g, h, i）、曲全体（j）の各情報を、決まった区切り記号でつないだ 1 つの文字列です。

## 2. フルコンテキストの書式

[1] の書式を、行を分けずに書くと次のとおりです（実際のファイルでは 1 行に続けて書きます）。

```text
p1@p2^p3-p4+p5=p6_p7%p8^p9_p10~p11-p12!p13[p14$p15]p16
/A:a1-a2-a3@a4~a5
/B:b1_b2_b3@b4|b5
/C:c1+c2+c3@c4&c5
/D:d1!d2#d3$d4%d5|d6&d7;d8-d9
/E:e1]e2^e3=e4~e5!e6@e7#e8+e9]e10$e11|e12[e13&e14]e15=e16^e17~e18#e19_e20;e21$e22&e23%e24[e25|e26]e27-e28^e29+e30~e31=e32@e33$e34!e35%e36#e37|e38|e39-e40&e41&e42+e43[e44;e45]e46;e47~e48~e49^e50^e51@e52[e53#e54=e55!e56~e57+e58!e59^e60
/F:f1#f2#f3-f4$f5$f6+f7%f8;f9
/G:g1_g2
/H:h1_h2
/I:i1_i2
/J:j1~j2@j3
```

### 各ブロックの要素数

| ブロック | 接頭辞 | 要素数 | 対象           |
| -------- | ------ | ------ | -------------- |
| p        | なし   | 16     | 音素           |
| A        | `/A:`  | 5      | 直前の音節     |
| B        | `/B:`  | 5      | 現在の音節     |
| C        | `/C:`  | 5      | 直後の音節     |
| D        | `/D:`  | 9      | 直前のノート   |
| E        | `/E:`  | 60     | 現在のノート   |
| F        | `/F:`  | 9      | 直後のノート   |
| G        | `/G:`  | 2      | 直前のフレーズ |
| H        | `/H:`  | 2      | 現在のフレーズ |
| I        | `/I:`  | 2      | 直後のフレーズ |
| J        | `/J:`  | 3      | 曲全体         |

D と F は 9 要素しかなく、E の e10〜e60 に当たる要素はファイルに書かれません（[2]：「DO NOT ACCESS (not written in file)」）。

### 表の凡例

- **型**：[2] に書かれた想定のデータ型です。空欄は [2] に記載がないことを表します。
- **区切り（前／後）**：その値の直前と直後にある区切り記号です。
- **備考**：[2] に書かれた Sinsy の出力の確認メモなどです。[1] の定義ではありません。

---

## 3. p：音素コンテキスト

| 記号 | 区切り（前／後） | 型  | 定義                                                                                  | 日本語訳・補足（[2]）                                                                     |
| ---- | ---------------- | --- | ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| p1   | 先頭 ／ `@`      | str | the language independent phoneme identity                                             | 音素の分類。c（子音）、v（母音）、p（ポーズ）、b（ブレス）                                |
| p2   | `@` ／ `^`       | str | the phoneme identity before the previous phoneme                                      | 2 つ前の音素記号                                                                          |
| p3   | `^` ／ `-`       | str | the previous phoneme identity                                                         | 直前の音素記号                                                                            |
| p4   | `-` ／ `+`       | str | the current phoneme identity                                                          | 現在の音素記号                                                                            |
| p5   | `+` ／ `=`       | str | the next phoneme identity                                                             | 直後の音素記号                                                                            |
| p6   | `=` ／ `_`       | str | the phoneme identity after the next phoneme                                           | 2 つ後の音素記号                                                                          |
| p7   | `_` ／ `%`       | str | the phoneme flag before the previous phoneme                                          | 2 つ前の音素フラグ                                                                        |
| p8   | `%` ／ `^`       | str | the previous phoneme flag                                                             | 直前の音素フラグ                                                                          |
| p9   | `^` ／ `_`       | str | the current phoneme flag                                                              | 現在の音素フラグ                                                                          |
| p10  | `_` ／ `~`       | str | the next phoneme flag                                                                 | 直後の音素フラグ                                                                          |
| p11  | `~` ／ `-`       | str | the phoneme flag after the next phoneme                                               | 2 つ後の音素フラグ                                                                        |
| p12  | `-` ／ `!`       | int | position of the current phoneme identity in the syllable (forward)                    | 音節内での位置（先頭から数えて何番目か、1 始まり）                                        |
| p13  | `!` ／ `[`       | int | position of the current phoneme identity in the syllable (backward)                   | 音節内での位置（末尾から数えて何番目か、1 始まり）                                        |
| p14  | `[` ／ `$`       | int | the distance from the previous vowel in the current syllable to the current consonant | 同じ音節内の直前の母音からの距離（子音のみ）。備考：Sinsy の出力と 1 ずれている可能性あり |
| p15  | `$` ／ `]`       | int | the distance from the current consonant to the next vowel in the current syllable     | 同じ音節内の直後の母音までの距離（子音のみ）。備考：Sinsy の出力と 1 ずれている可能性あり |
| p16  | `]` ／ `/A:`     | –   | undefined context                                                                     | 未定義                                                                                    |

※ [1] の原文では p6 の定義が "idendity" と誤記されています。

## 4. A / B / C：音節コンテキスト

### A：直前の音節（`/A:a1-a2-a3@a4~a5`）

| 記号 | 区切り（前／後） | 型  | 定義                                                              | 日本語訳・補足（[2]）                              |
| ---- | ---------------- | --- | ----------------------------------------------------------------- | -------------------------------------------------- |
| a1   | `/A:` ／ `-`     | int | the number of phonemes in the previous syllable                   | 直前の音節に含まれる音素の数                       |
| a2   | `-` ／ `-`       | int | position of the previous syllable identity in the note (forward)  | 直前の音節のノート内での位置（先頭から、1 始まり） |
| a3   | `-` ／ `@`       | int | position of the previous syllable identity in the note (backward) | 直前の音節のノート内での位置（末尾から、1 始まり） |
| a4   | `@` ／ `~`       | str | the language of the previous syllable                             | 直前の音節の言語                                   |
| a5   | `~` ／ `/B:`     | str | the language dependent context of the previous syllable           | 直前の音節の言語依存コンテキスト                   |

### B：現在の音節（`/B:b1_b2_b3@b4|b5`）

| 記号 | 区切り（前／後） | 型  | 定義                                                             | 日本語訳・補足（[2]）                                                          |
| ---- | ---------------- | --- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| b1   | `/B:` ／ `_`     | int | the number of phonemes in the current syllable                   | 現在の音節に含まれる音素の数                                                   |
| b2   | `_` ／ `_`       | int | position of the current syllable identity in the note (forward)  | 現在の音節のノート内での位置（先頭から）。備考：「っ」を含むと値がおかしくなる |
| b3   | `_` ／ `@`       | int | position of the current syllable identity in the note (backward) | 現在の音節のノート内での位置（末尾から）                                       |
| b4   | `@` ／ `\|`      | str | the language of the current syllable                             | 現在の音節の言語                                                               |
| b5   | `\|` ／ `/C:`    | str | the language dependent context of the current syllable           | 現在の音節の言語依存コンテキスト                                               |

### C：直後の音節（`/C:c1+c2+c3@c4&c5`）

| 記号 | 区切り（前／後） | 型  | 定義                                                          | 日本語訳・補足（[2]）                              |
| ---- | ---------------- | --- | ------------------------------------------------------------- | -------------------------------------------------- |
| c1   | `/C:` ／ `+`     | int | the number of phonemes in the next syllable                   | 直後の音節に含まれる音素の数                       |
| c2   | `+` ／ `+`       | int | position of the next syllable identity in the note (forward)  | 直後の音節のノート内での位置（先頭から、1 始まり） |
| c3   | `+` ／ `@`       | int | position of the next syllable identity in the note (backward) | 直後の音節のノート内での位置（末尾から、1 始まり） |
| c4   | `@` ／ `&`       | str | the language of the next syllable                             | 直後の音節の言語                                   |
| c5   | `&` ／ `/D:`     | str | the language dependent context of the next syllable           | 直後の音節の言語依存コンテキスト                   |

## 5. D / E / F：ノートコンテキスト

### 単位の読み方

| [1] の表現                    | 意味                                             |
| ----------------------------- | ------------------------------------------------ |
| by the syllable               | 音節の数                                         |
| by 0.01 second                | 10 ms 単位                                       |
| by 1.0 second                 | 1 秒単位（e43, e44, e51, e52 だけがこの単位）    |
| by one-third of the 32nd note | 32 分音符の 1/3、つまり 96 分音符を 1 とする単位 |
| by the note                   | ノートの数                                       |
| by %                          | 百分率                                           |
| (forward) / (backward)        | 先頭から数えるか、末尾から数えるか               |

### D：直前のノート（`/D:d1!d2#d3$d4%d5|d6&d7;d8-d9`）

| 記号 | 区切り（前／後） | 型  | 定義                                                          | 日本語訳                            |
| ---- | ---------------- | --- | ------------------------------------------------------------- | ----------------------------------- |
| d1   | `/D:` ／ `!`     | str | the absolute pitch of the previous note (C0-G9)               | 直前のノートの絶対音高（C0〜G9）    |
| d2   | `!` ／ `#`       | int | the relative pitch of the previous note (0-11)                | 直前のノートの相対音高（0〜11）     |
| d3   | `#` ／ `$`       | int | the key of the previous note (the number of sharp)            | 直前のノートの調（♯ の数）          |
| d4   | `$` ／ `%`       | str | the beat of the previous note                                 | 直前のノートの拍子                  |
| d5   | `%` ／ `\|`      | int | the tempo of the previous note                                | 直前のノートのテンポ                |
| d6   | `\|` ／ `&`      | int | the length of the previous note by the syllable               | 直前のノートの長さ（音節数）        |
| d7   | `&` ／ `;`       | int | the length of the previous note by 0.01 second                | 直前のノートの長さ（10 ms 単位）    |
| d8   | `;` ／ `-`       | int | the length of the previous note by one-third of the 32nd note | 直前のノートの長さ（96 分音符単位） |
| d9   | `-` ／ `/E:`     | –   | undefined context                                             | 未定義                              |

### E：現在のノート（`/E:e1]e2^e3=…!e59^e60`）

#### e1〜e9：ノートの基本情報

| 記号 | 区切り（前／後） | 型  | 定義                                                         | 日本語訳・補足（[2]）            |
| ---- | ---------------- | --- | ------------------------------------------------------------ | -------------------------------- |
| e1   | `/E:` ／ `]`     | str | the absolute pitch of the current note (C0-G9)               | 現在のノートの絶対音高（C0〜G9） |
| e2   | `]` ／ `^`       | int | the relative pitch of the current note (0-11)                | 現在のノートの相対音高（0〜11）  |
| e3   | `^` ／ `=`       | int | the key of the current note (the number of sharp)            | 現在のノートの調（♯ の数）       |
| e4   | `=` ／ `~`       | str | the beat of the current note                                 | 拍子                             |
| e5   | `~` ／ `!`       | int | the tempo of the current note                                | テンポ                           |
| e6   | `!` ／ `@`       | int | the length of the current note by the syllable               | ノートの長さ（ノート内の音節数） |
| e7   | `@` ／ `#`       | int | the length of the current note by 0.01 second                | ノートの長さ（10 ms 単位）       |
| e8   | `#` ／ `+`       | int | the length of the current note by one-third of the 32nd note | ノートの長さ（96 分音符単位）    |
| e9   | `+` ／ `]`       | str | undefined context                                            | 未定義                           |

#### e10〜e17：小節内での位置

| 記号 | 区切り（前／後） | 型  | 定義                                                                                                  | 日本語訳・補足（[2]）                          |
| ---- | ---------------- | --- | ----------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| e10  | `]` ／ `$`       |     | position of the current note identity in the current measure by the note (forward)                    | 小節内で何番目のノートか（先頭から）           |
| e11  | `$` ／ `\|`      |     | position of the current note identity in the current measure by the note (backward)                   | 小節内で何番目のノートか（末尾から）           |
| e12  | `\|` ／ `[`      |     | position of the current note identity in the current measure by 0.01 second (forward)                 | 小節内での開始位置（10 ms 単位、先頭から）     |
| e13  | `[` ／ `&`       |     | position of the current note identity in the current measure by 0.01 second (backward)                | 小節内での位置（10 ms 単位、末尾から）         |
| e14  | `&` ／ `]`       |     | position of the current note identity in the current measure by one-third of the 32nd note (forward)  | 小節内での開始位置（96 分音符単位、先頭から）  |
| e15  | `]` ／ `=`       |     | position of the current note identity in the current measure by one-third of the 32nd note (backward) | 小節内での位置（96 分音符単位、末尾から）      |
| e16  | `=` ／ `^`       |     | position of the current note identity in the current measure by % (forward)                           | 小節内での開始位置（%、先頭から）              |
| e17  | `^` ／ `~`       |     | position of the current note identity in the current measure by % (backward)                          | 小節内での位置（%、末尾から）。備考：100 − e16 |

※ [1] の原文では e11 の "backward" が "backword" と誤記されています。

#### e18〜e25：フレーズ内での位置

| 記号 | 区切り（前／後） | 型  | 定義                                                                                                 | 日本語訳・補足（[2]）                                                           |
| ---- | ---------------- | --- | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| e18  | `~` ／ `#`       | int | position of the current note identity in the current phrase by the note (forward)                    | フレーズ内で何番目のノートか（先頭から）                                        |
| e19  | `#` ／ `_`       | int | position of the current note identity in the current phrase by the note (backward)                   | フレーズ内で何番目のノートか（末尾から）                                        |
| e20  | `_` ／ `;`       | int | position of the current note identity in the current phrase by 0.01 second (forward)                 | フレーズ内での開始位置（10 ms 単位、先頭から）。備考：実際は 0.1 秒単位に見える |
| e21  | `;` ／ `$`       | int | position of the current note identity in the current phrase by 0.01 second (backward)                | フレーズ内での位置（10 ms 単位、末尾から）                                      |
| e22  | `$` ／ `&`       | int | position of the current note identity in the current phrase by one-third of the 32nd note (forward)  | フレーズ内での開始位置（96 分音符単位、先頭から）                               |
| e23  | `&` ／ `%`       | int | position of the current note identity in the current phrase by one-third of the 32nd note (backward) | フレーズ内での位置（96 分音符単位、末尾から）                                   |
| e24  | `%` ／ `[`       | int | position of the current note identity in the current phrase by % (forward)                           | フレーズ内での開始位置（%、先頭から）                                           |
| e25  | `[` ／ `\|`      | int | position of the current note identity in the current phrase by % (backward)                          | フレーズ内での位置（%、末尾から）。備考：100 − e24                              |

#### e26〜e28：スラーと強弱記号

| 記号 | 区切り（前／後） | 型  | 定義                                                                  | 日本語訳・補足（[2]）                         |
| ---- | ---------------- | --- | --------------------------------------------------------------------- | --------------------------------------------- |
| e26  | `\|` ／ `]`      |     | whether slur or not in between the current note and the previous note | 直前のノートとスラーでつながっているか（0/1） |
| e27  | `]` ／ `-`       |     | whether slur or not in between the current note and the next note     | 直後のノートとスラーでつながっているか（0/1） |
| e28  | `-` ／ `^`       |     | dynamic mark of the current note                                      | 強弱記号（f、p など）。記号がないときは `n`   |

#### e29〜e40：アクセント・スタッカートまでの距離

| 記号 | 区切り（前／後） | 定義                                                                                          | 日本語訳                                    |
| ---- | ---------------- | --------------------------------------------------------------------------------------------- | ------------------------------------------- |
| e29  | `^` ／ `+`       | the distance between the current note and the next accent by the note                         | 次のアクセントまでの距離（ノート数）        |
| e30  | `+` ／ `~`       | the distance between the current note and the previous accent by the note                     | 前のアクセントからの距離（ノート数）        |
| e31  | `~` ／ `=`       | the distance between the current note and the next accent by 0.01 second                      | 次のアクセントまでの距離（10 ms 単位）      |
| e32  | `=` ／ `@`       | the distance between the current note and the previous accent by 0.01 second                  | 前のアクセントからの距離（10 ms 単位）      |
| e33  | `@` ／ `$`       | the distance between the current note and the next accent by one-third of the 32nd note       | 次のアクセントまでの距離（96 分音符単位）   |
| e34  | `$` ／ `!`       | the distance between the current note and the previous accent by one-third of the 32nd note   | 前のアクセントからの距離（96 分音符単位）   |
| e35  | `!` ／ `%`       | the distance between the current note and the next staccato by the note                       | 次のスタッカートまでの距離（ノート数）      |
| e36  | `%` ／ `#`       | the distance between the current note and the previous staccato by the note                   | 前のスタッカートからの距離（ノート数）      |
| e37  | `#` ／ `\|`      | the distance between the current note and the next staccato by 0.01 second                    | 次のスタッカートまでの距離（10 ms 単位）    |
| e38  | `\|` ／ `\|`     | the distance between the current note and the previous staccato by 0.01 second                | 前のスタッカートからの距離（10 ms 単位）    |
| e39  | `\|` ／ `-`      | the distance between the current note and the next staccato by one-third of the 32nd note     | 次のスタッカートまでの距離（96 分音符単位） |
| e40  | `-` ／ `&`       | the distance between the current note and the previous staccato by one-third of the 32nd note | 前のスタッカートからの距離（96 分音符単位） |

#### e41〜e56：クレッシェンド・デクレッシェンド内での位置

| 記号 | 区切り（前／後） | 定義                                                                                             | 日本語訳                                            |
| ---- | ---------------- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------- |
| e41  | `&` ／ `&`       | position of the current note in the current crescendo by the note (forward)                      | クレッシェンド内の位置（ノート数、先頭から）        |
| e42  | `&` ／ `+`       | position of the current note in the current crescendo by the note (backward)                     | クレッシェンド内の位置（ノート数、末尾から）        |
| e43  | `+` ／ `[`       | position of the current note in the current crescendo by 1.0 second (forward)                    | クレッシェンド内の位置（1 秒単位、先頭から）        |
| e44  | `[` ／ `;`       | position of the current note in the current crescendo by 1.0 second (backward)                   | クレッシェンド内の位置（1 秒単位、末尾から）        |
| e45  | `;` ／ `]`       | position of the current note in the current crescendo by one-third of the 32nd note (forward)    | クレッシェンド内の位置（96 分音符単位、先頭から）   |
| e46  | `]` ／ `;`       | position of the current note in the current crescendo by one-third of the 32nd note (backward)   | クレッシェンド内の位置（96 分音符単位、末尾から）   |
| e47  | `;` ／ `~`       | position of the current note in the current crescendo by % (forward)                             | クレッシェンド内の位置（%、先頭から）               |
| e48  | `~` ／ `~`       | position of the current note in the current crescendo by % (backward)                            | クレッシェンド内の位置（%、末尾から）               |
| e49  | `~` ／ `^`       | position of the current note in the current decrescendo by the note (forward)                    | デクレッシェンド内の位置（ノート数、先頭から）      |
| e50  | `^` ／ `^`       | position of the current note in the current decrescendo by the note (backward)                   | デクレッシェンド内の位置（ノート数、末尾から）      |
| e51  | `^` ／ `@`       | position of the current note in the current decrescendo by 1.0 second (forward)                  | デクレッシェンド内の位置（1 秒単位、先頭から）      |
| e52  | `@` ／ `[`       | position of the current note in the current decrescendo by 1.0 second (backward)                 | デクレッシェンド内の位置（1 秒単位、末尾から）      |
| e53  | `[` ／ `#`       | position of the current note in the current decrescendo by one-third of the 32nd note (forward)  | デクレッシェンド内の位置（96 分音符単位、先頭から） |
| e54  | `#` ／ `=`       | position of the current note in the current decrescendo by one-third of the 32nd note (backward) | デクレッシェンド内の位置（96 分音符単位、末尾から） |
| e55  | `=` ／ `!`       | position of the current note in the current decrescendo by % (forward)                           | デクレッシェンド内の位置（%、先頭から）             |
| e56  | `!` ／ `~`       | position of the current note in the current decrescendo by % (backward)                          | デクレッシェンド内の位置（%、末尾から）             |

#### e57〜e60：音高差と未定義

| 記号 | 区切り（前／後） | 型  | 定義                                                    | 日本語訳               |
| ---- | ---------------- | --- | ------------------------------------------------------- | ---------------------- |
| e57  | `~` ／ `+`       | str | pitch difference between the current and previous notes | 直前のノートとの音高差 |
| e58  | `+` ／ `!`       | str | pitch difference between the current and next notes     | 直後のノートとの音高差 |
| e59  | `!` ／ `^`       | str | （[1] に定義なし）                                      | 未定義                 |
| e60  | `^` ／ `/F:`     | str | （[1] に定義なし）                                      | 未定義                 |

※ e59 と e60 は、[1] の書式には出てきますが、説明の一覧にはありません。[2] では "undefined context"（未定義）として扱っています。

### F：直後のノート（`/F:f1#f2#f3-f4$f5$f6+f7%f8;f9`）

| 記号 | 区切り（前／後） | 型  | 定義                                                      | 日本語訳                            |
| ---- | ---------------- | --- | --------------------------------------------------------- | ----------------------------------- |
| f1   | `/F:` ／ `#`     | str | the absolute pitch of the next note (C0-G9)               | 直後のノートの絶対音高（C0〜G9）    |
| f2   | `#` ／ `#`       | int | the relative pitch of the next note (0-11)                | 直後のノートの相対音高（0〜11）     |
| f3   | `#` ／ `-`       | int | the key of the next note (the number of sharp)            | 直後のノートの調（♯ の数）          |
| f4   | `-` ／ `$`       | str | the beat of the next note                                 | 直後のノートの拍子                  |
| f5   | `$` ／ `$`       | int | the tempo of the next note                                | 直後のノートのテンポ                |
| f6   | `$` ／ `+`       | int | the length of the next note by the syllable               | 直後のノートの長さ（音節数）        |
| f7   | `+` ／ `%`       | int | the length of the next note by 0.01 second                | 直後のノートの長さ（10 ms 単位）    |
| f8   | `%` ／ `;`       | int | the length of the next note by one-third of the 32nd note | 直後のノートの長さ（96 分音符単位） |
| f9   | `;` ／ `/G:`     | int | undefined context                                         | 未定義                              |

## 6. G / H / I：フレーズコンテキスト

| 記号 | 区切り（前／後） | 型  | 定義                                           | 日本語訳               |
| ---- | ---------------- | --- | ---------------------------------------------- | ---------------------- |
| g1   | `/G:` ／ `_`     | int | the number of syllables in the previous phrase | 直前のフレーズの音節数 |
| g2   | `_` ／ `/H:`     | int | the number of phonemes in the previous phrase  | 直前のフレーズの音素数 |
| h1   | `/H:` ／ `_`     | int | the number of syllables in the current phrase  | 現在のフレーズの音節数 |
| h2   | `_` ／ `/I:`     | int | the number of phonemes in the current phrase   | 現在のフレーズの音素数 |
| i1   | `/I:` ／ `_`     | int | the number of syllables in the next phrase     | 直後のフレーズの音節数 |
| i2   | `_` ／ `/J:`     | int | the number of phonemes in the next phrase      | 直後のフレーズの音素数 |

## 7. J：曲全体のコンテキスト（`/J:j1~j2@j3`）

| 記号 | 区切り（前／後） | 型  | 定義                                                                       | 日本語訳            |
| ---- | ---------------- | --- | -------------------------------------------------------------------------- | ------------------- |
| j1   | `/J:` ／ `~`     | int | the number of syllables in this song / the number of measures in this song | 曲の音節数 ÷ 小節数 |
| j2   | `~` ／ `@`       | int | the number of phonemes in this song / the number of measures in this song  | 曲の音素数 ÷ 小節数 |
| j3   | `@` ／ 行末      | int | the number of phrases in this song                                         | 曲のフレーズ数      |

---

## 付録：パースのヒント

`/A:` などの接頭辞を取り除くと、すべての値は区切り記号 `= + - ~ ! @ # $ % ^ & ; _ | [ ]` のどれかで区切られています。utaupy の旧実装（`hts_old.py`, `full2csv.py`）では、この性質を使って次のように分割しています。

```python
import re

def split_full_context(context: str) -> list[list[str]]:
    blocks = re.split('/.:', context)  # p, A, B, ..., J の 11 ブロック
    sep = '[{}]'.format(re.escape('=+-~!@#$%^&;_|[]'))
    return [re.split(sep, block) for block in blocks]
```

ただし、音素記号（p2〜p6）や e57・e58 などの値に、区切り記号と同じ文字（`-` など）が入ると、正しく分割できません。値に入りうる文字を確認してから使ってください。
