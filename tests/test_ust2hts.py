"""ust2hts の時刻計算(偶数丸めの誤差が累積しないこと)のテスト"""

from __future__ import annotations

from decimal import Decimal

from utaupy import hts, ust
from utaupy.utils import ustobj2songobj

TABLE = {'あ': ['a']}


def make_song(lengths: list[int], tempo: float = 120) -> hts.Song:
    """長さ[tick]のリストから、全音符が『あ』の Song を作る。"""
    u = ust.Ust()
    for length in lengths:
        note = ust.Note()
        note.lyric = 'あ'
        note.length = length
        u.notes.append(note)
    u.tempo = tempo
    return ustobj2songobj(u, TABLE)


def end_100ns(song: hts.Song) -> int:
    """最後の音素の終了時刻[100ns]"""
    return int(song.all_phonemes[-1].end)


def test_hoshifuru_210_210() -> None:
    """210 tick は 10.5 → 偶数丸めで 10 になり 20 tick ずつ短くなっていた。"""
    song = make_song([210, 210] * 3)
    # BPM120: 1 tick = 1/960 s = 10416.666.. (100ns)
    assert end_100ns(song) == round(1260 * 5_000_000 / 480)  # 6 * 210 tick
    assert song.all_notes[0].length == 10  # e8 の表現は従来どおり
    assert song.all_notes[0].length_10ms == 22  # 210 tick = 218.75 ms


def test_tempo_change() -> None:
    """テンポが異なるノートでも、生の tick から計算する。"""
    u = ust.Ust()
    for length, tempo in [(210, 120), (210, 90), (210, 150)]:
        note = ust.Note()
        note.lyric = 'あ'
        note.length = length
        note.tempo = tempo
        u.notes.append(note)
    u.tempo = 120
    song = ustobj2songobj(u, TABLE)
    expected = sum(Decimal(210) * 600_000_000 / 480 / t for t in (120, 90, 150))
    assert abs(end_100ns(song) - expected) <= 1


def test_triplet() -> None:
    """160 tick の 3 連符は 3 つでちょうど 480 tick。"""
    song = make_song([160] * 3)
    assert end_100ns(song) == 5_000_000
    assert [n.length for n in song.all_notes] == [8, 8, 8]


def test_e22_uses_unrounded_length() -> None:
    """e22 は丸め前の累積から 1 回だけ丸める。(10.5*3=31.5 → 32)"""
    song = make_song([210, 210, 210, 210])
    assert song.all_notes[3].contexts[21] == 32


def test_beat_position() -> None:
    """拍内位置の階層と ±5 tick の吸着"""
    from utaupy.utils._ust2hts import BEAT_OTHER, beat_position

    assert [beat_position(t) for t in (0, 960, 240, 120, 160, 60, 80, 20)] == [1, *range(1, 8)]
    assert beat_position(479) == 1  # 1 tick のずれは吸着する
    assert beat_position(245) == 2
    assert beat_position(10) == BEAT_OTHER


def test_beat_position_field() -> None:
    """beat_position_field=True で休符以外の e9 に書き、既定では xx のまま"""
    u = ust.Ust()
    for lyric, length in [('あ', 240), ('R', 120), ('あ', 120), ('あ', 480)]:
        note = ust.Note()
        note.lyric = lyric
        note.length = length
        u.notes.append(note)
    u.tempo = 120
    table = {**TABLE, 'R': ['pau']}
    assert [n.contexts[8] for n in ustobj2songobj(u, table).all_notes] == ['xx'] * 4
    song = ustobj2songobj(u, table, beat_position_field=True)
    assert [n.contexts[8] for n in song.all_notes] == [1, 'xx', 3, 1]
