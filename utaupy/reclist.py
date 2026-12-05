#! /usr/bin/env python3
# Copyright (c) oatsu

"""UTAUの録音リストを扱うモジュール。

録音リストは休憩する部分で空白行を入れてね
"""

import re
from pprint import pprint


def main() -> None:
    """直接実行されたときの動作"""
    print('---録音リストを扱うためのモジュールです。importして使ってね。---')
    print('録音リスト読み取り動作チェックをします。')
    # pathを標準入力
    path_reclist = input('録音リストのパスを入力してください。\n>>> ')
    # OREMOのコメントの扱いを質問
    oremo = input('OREMO用のコメントを含んでいますか？(Y/n)\n>>> ') in [
        'Y',
        'y',
        'Ｙ',  # noqa: RUF001 (全角入力の判定が目的)
        'ｙ',  # noqa: RUF001 (全角入力の判定が目的)
    ]
    # 録音リストの空行の扱いを質問
    remove_blankline = input('空行を削除しますか？(Y/n)\n>>> ') in [
        'Y',
        'y',
        'Ｙ',  # noqa: RUF001 (全角入力の判定が目的)
        'ｙ',  # noqa: RUF001 (全角入力の判定が目的)
    ]
    # 録音リストを読み取る
    reclist = load(path_reclist, remove_blankline=remove_blankline, oremo=oremo)
    print('\n取得結果---------------------------')
    pprint(reclist)
    print('-----------------------------------')


def load(
    path: str,
    mode: str = 'r',
    encoding: str = 'cp932',
    remove_blankline: bool = True,
    oremo: bool = False,
) -> list[str]:
    """録音リストを読み取ってオブジェクト生成。

    path    : 録音リストのパス
    mode    : ファイルをopen()するときののモード
    rmblank : 空行を削除するかどうか
    oremo   : 録音ソフトウェア「OREMO」用のコメントの有無。あるならTrue
    """
    # 録音リストのデータ用リスト
    lines: list[str] = []

    # OREMOのコメントを無視する
    if oremo:
        with open(path, mode=mode, encoding=encoding) as f:
            lines = [line.strip().split()[0] for line in f.readlines()]
    # OREMOのコメントを無視しないが、全角スペースで分割する
    else:
        with open(path, mode=mode, encoding=encoding) as f:
            for line in f.readlines():
                lines += re.split('[　 ]', line.strip())
    # 空行を削除する
    if remove_blankline:
        lines = [v for v in lines if v != '']

    return lines


if __name__ == '__main__':
    main()
    input('Press Enter to exit.')
