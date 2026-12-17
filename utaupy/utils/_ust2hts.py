#! /usr/bin/env python3
# Copyright (c) 2020 oatsu
"""USTファイルをHTSフルラベルに変換する。

Songオブジェクトを使って生成する。
いまのところ日本語にしか対応していないので注意。

対象
    CQS:
        p11, p12, p13, p14
        a1, a2, a3,
        b1, b2, b3,
        c1, c2, c3,
        d1, d2, d3, (d5), d6, d7, d8,
        e1, e2, e3, (e5), e6, e7, e8, e57, e58,
        f1, f2, f3, (f5), f6, f7, f8
    QS:
        p1, p3, p4, p5

d2, d3, e2, e3, f2, f3 はスケール判定が必要なため、実行時にキー(スケール)を指定する必要がある。
キーを指定しない場合は上記の値は'xx'のままにする。
d3, e3, f3 には 'xx' を代入する。歌うときに休符の学習データ引っ張ってきそうな気はする。
"""

from __future__ import annotations

from decimal import Decimal

import utaupy as up

# 拍内位置 (onset tick mod 480) の階層。粗い順に判定し、該当した番号 (1 始まり) を返す。
# beat, 8th, 16th, 8th 3 連, 32nd, 16th 3 連, 1/96。どれにも当たらなければ other。
BEAT_GRIDS: tuple[int, ...] = (480, 240, 120, 160, 60, 80, 20)
BEAT_OTHER = len(BEAT_GRIDS) + 1


def beat_position(onset_tick: int, tolerance: int = 5) -> int:
    """拍内位置 (onset tick)の階層 (1: beat ... 7: 1/96、8: other) を返す。

    1 tick のずれなどを吸収するため、各グリッドから ±tolerance tick 以内なら吸着する。
    """
    for level, grid in enumerate(BEAT_GRIDS, start=1):
        r = onset_tick % grid
        if min(r, grid - r) <= tolerance:
            return level
    return BEAT_OTHER


def ustnote2htsnote(
    ust_note: up.ust.Note, d_table: dict[str, list[str]], key_of_the_note: int | None = None
) -> up.hts.Note:
    """utaupy.ust.Note を utaupy.hts.Note に変換する。"""
    # ノート全体の情報を登録
    hts_note = up.hts.Note()
    # e1
    hts_note.notenum = ust_note.notenum
    # e2-e3
    if key_of_the_note is not None:
        # e2
        hts_note.relative_pitch = (ust_note.notenum - key_of_the_note) % 12
        # e3
        hts_note.key = key_of_the_note
    # e4----------------------------------------
    # NOTE: 拍子情報を扱うTimeSignaturesエントリがUSTに実装されたら有効化する。
    # if ust_note.timesignatures is not None:
    #     hts_note.beat = '/'.join(
    #         ust_note.timesignatures.strip('()').split('/')[:2]
    #     )
    # ------------------------------------------
    # e5
    hts_note.tempo = Decimal(ust_note.tempo)
    # e8
    hts_note.length = round(ust_note.length / 20)
    # lab 時刻などは、e8 の丸め誤差が累積しないよう生の tick から計算する。
    hts_note.length_tick = int(ust_note.length)

    # UST内のノートの歌詞を空白で区切る
    kana_lyrics = ust_note.lyric.replace('っ', ' っ ').split()

    # TODO: 音節数を2以上にできるようにする
    hts_syllable = up.hts.Syllable()
    # かな→ローマ字 で音素変換する
    phonemes = []
    for lyric in kana_lyrics:
        phonemes += d_table.get(lyric, [lyric])
    # 音素を追加していく
    for phoneme in phonemes:
        hts_phoneme = up.hts.Phoneme()
        # p4
        hts_phoneme.identity = phoneme
        # p9
        # ustのローカルフラグが設定されている時だけp9に記入
        if ust_note.flags != '':
            hts_phoneme.flag = ust_note.flags
        # 音節に追加
        hts_syllable.append(hts_phoneme)
    hts_note.append(hts_syllable)

    return hts_note


def ustobj2songobj(
    ust: up.ust.Ust,
    d_table: dict[str, list[str]],
    key_of_the_note: int | None = None,
    beat_position_field: bool = False,
) -> up.hts.Song:
    """Ustオブジェクトをノートごとに処理して、HTS用に変換する。

    日本語歌詞を想定するため、音節数は1とする。促音に注意。

    ust: Ustオブジェクト
    d_table: 日本語→ローマ字変換テーブル

    key_of_the_note:
        曲のキーだが、USTからは判定できない。
        Sinsyでは 0 ~ 11 または 'xx' である。

    beat_position_field:
        True のとき、休符以外のノートの e9 (Sinsy で未定義、常に xx) に
        拍内位置の階層 (beat_position) を整数で書く。
    """
    song = up.hts.Song()
    ust_notes = ust.notes
    # Noteオブジェクトの種類を変換
    for ust_note in ust_notes:
        hts_note = ustnote2htsnote(ust_note, d_table, key_of_the_note=key_of_the_note)
        song.append(hts_note)

    # ノート長や位置などを自動補完
    song.autofill()
    # 発声開始時刻と終了時刻をノート長に応じて設定
    song.reset_time()
    if beat_position_field:
        onset_tick = 0
        for ust_note, hts_note in zip(ust_notes, song.all_notes, strict=True):
            if not hts_note.is_rest():
                hts_note.contexts[8] = beat_position(onset_tick)
            onset_tick += int(ust_note.length)
    return song


def ust2hts(
    path_ust: str,
    path_hts: str,
    path_table: str,
    strict_sinsy_style: bool = True,
    as_mono: bool = False,
    beat_position_field: bool = False,
) -> None:
    """USTファイルをLABファイルに変換する。

    beat_position_field: e9 に拍内位置の階層を書く (ustobj2songobj を参照)。
    """
    ust = up.ust.load(path_ust)
    d_table = up.table.load(path_table, encoding='utf-8')
    # Ust → HTSFullLabel
    hts_song = ustobj2songobj(ust, d_table, beat_position_field=beat_position_field)
    # HTSFullLabel中の重複データを削除して整理
    # ファイル出力
    hts_song.write(path_hts, strict_sinsy_style=strict_sinsy_style, as_mono=as_mono)


# def __ust2hts_with_precise_time(
#         path_ust: str, path_hts: str, path_table: str,
#         strict_sinsy_style: bool = True, as_mono: bool = False):
#     """
#     USTファイルをLABファイルに変換する。時刻の詳細を保った状態で保存する。
#     1tick = 1,470,000
#     4分音符 = 480tick = 705,600,000
#     """
#     ust = up.ust.load(path_ust)
#     d_table = up.table.load(path_table, encoding='utf-8')
#     # Ust → HTSFullLabel
#     hts_song = ustobj2songobj(ust, d_table)

#     # ノート数が一致することを確認する
#     assert len(ust.notes) == len(hts_song.all_notes)
#     # 時刻を再計算する。SynthVと同じ仕様
#     ust_note_length_x1470000 = [note.length * 1470000 for note in ust.notes]
#     # HTSFullLabel中の重複データを削除して整理
#     # ファイル出力
#     hts_song.write(
#         path_hts, strict_sinsy_style=strict_sinsy_style, as_mono=as_mono)


def main() -> None:
    """USTファイルをLABファイルおよびJSONファイルに変換する。"""
    from glob import glob
    from os.path import isfile, join, splitext

    # 各種パスを指定
    ust_dir = input('Select a directory or a UST file: ').strip('"')
    ust_files = [ust_dir] if isfile(ust_dir) else glob(join(ust_dir, '*.ust'))
    path_table = input('path_table: ')

    for path_in in ust_files:
        path_out = f'{splitext(path_in)[0]}.lab'
        try:
            # 変換
            ust2hts(path_in, path_out, path_table, strict_sinsy_style=False)
        except Exception as e:
            raise Exception(f'Some exception was raised while processing {path_in}') from e


if __name__ == '__main__':
    main()
