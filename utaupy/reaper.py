#! /usr/bin/env python3
# Copyright (c) oatsu
"""REAPERのリージョンCSVを扱うモジュールです。

BOMなしUTF-8じゃないとREAPERは読み込んでくれません。
REAPER v5, v6 で動作確認

各行は "連番タグ,名前,開始時刻,終了時刻,長さ" になってる。
時刻は x.y.zz (小節.拍.割合(4/4拍子の時は8分音符:50, 16分音符:25))

時刻の zz は 4/4, 4/4 拍子の時は  8分音符:50 16分音符:25 の表記
                  6/8 拍子の時は 16分音符:50 32分音符:25 の表記

[例]---------------------------------------
  R1,_ああんいあう,5.1.00,9.1.00,4.0.00
  R2,_いいんういえ,9.1.00,13.1.00,4.0.00
-------------------------------------------

"""

from __future__ import annotations

import csv
from pathlib import Path
from pprint import pprint


def main() -> None:
    """直接実行されたときの挙動"""
    print('---REAPERのリージョンCSVを扱うモジュールです。importして使ってね。---')
    print('CSV読み取りテストをします。')
    path = input('CSVのパスを入力してください。\n>>> ')
    regioncsv = load(path)
    print()
    pprint(regioncsv)


def load(path: str | Path, mode: str = 'r', encoding: str = 'utf-8') -> RegionCsv:
    """REAPERのリージョンCSVを読み取る。"""
    # 文字コードの候補
    choices = ['utf-8', 'cp932']
    if encoding in choices:
        choices.remove(encoding)

    # 指定された文字コードで読み取ろうとする
    rows: list[list[str]]
    try:
        with open(path, mode=mode, encoding=encoding) as f:
            rows = list(csv.reader(f))

    # 上手くいかなかったらもう片方の文字コードで読み取る
    except UnicodeDecodeError as e:
        print('[WARN]', e)
        print(f'[INFO] 文字コードを {choices[0]} に変更して読み取ります。')
        with open(path, mode=mode, encoding=choices[0]) as f:
            rows = list(csv.reader(f))

    tmp: list[Region] = []
    # 行ごとにRegionオブジェクトを生成
    keys = tuple(rows[0])
    for v in rows[1:]:
        region = Region()
        region.values = dict(zip(keys, v))
        tmp.append(region)

    regioncsv = RegionCsv()
    regioncsv.values = tmp
    return regioncsv


class RegionCsv:
    """REAPERのリージョンCSV用のクラス"""

    def __init__(self) -> None:
        """空のリージョンリストを作る。"""
        # 辞書からなるリスト
        self.__l: list[Region] = []

    @property
    def values(self) -> list[Region]:
        """値を確認"""
        return self.__l

    @values.setter
    def values(self, regions: list[Region]) -> None:
        """値を代入"""
        self.__l = regions

    def append(self, region: Region) -> None:
        """Regionオブジェクトを末尾に追加"""
        self.__l.append(region)

    def write(self, path: str | Path, mode: str = 'w') -> None:
        """REAPERのリージョンに適したCSVを出力する。"""
        rows = [['#', 'Name', 'Start', 'End', 'Length']]
        for i, region in enumerate(self.__l):
            row = [f'R{i}', region.name, region.start, region.end, region.length]
            rows.append(row)
        # ファイル出力
        with open(path, mode=mode, encoding='utf-8', newline='\n') as f:
            writer = csv.writer(f)
            writer.writerows(rows)


class Region:
    """REAPERのリージョンひとつ分のクラス。辞書で値を持つ。"""

    def __init__(self) -> None:
        """空のリージョンを作る。"""
        self.__d: dict[str, str] = {'#': '', 'Name': '', 'Start': '', 'End': '', 'Length': ''}

    @property
    def values(self) -> dict[str, str]:
        """値を確認"""
        return self.__d

    @values.setter
    def values(self, d: dict[str, str]) -> None:
        """値を代入"""
        self.__d = d

    @property
    def name(self) -> str:
        """Name の値"""
        return self.__d['Name']

    @name.setter
    def name(self, x: str) -> None:
        self.__d['Name'] = x

    @property
    def start(self) -> str:
        """Start の値"""
        return self.__d['Start']

    @start.setter
    def start(self, x: str) -> None:
        self.__d['Start'] = x

    @property
    def end(self) -> str:
        """End の値"""
        return self.__d['End']

    @end.setter
    def end(self, x: str) -> None:
        self.__d['End'] = x

    @property
    def length(self) -> str:
        """Length の値"""
        return self.__d['Length']

    @length.setter
    def length(self, x: str) -> None:
        self.__d['Length'] = x


if __name__ == '__main__':
    main()
    print('Press enter to exit.')
