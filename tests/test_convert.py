"""utaupy.convert のテスト"""

from __future__ import annotations

from collections.abc import Callable

import pytest

from utaupy import convert
from utaupy.label import Label, Phoneme
from utaupy.otoini import Oto, OtoIni
from utaupy.ust import Note, Ust

DT = 100
WAV = 'song.wav'
TABLE: dict[str, list[str]] = {
    'R': ['pau'],
    'あ': ['a'],
    'か': ['k', 'a'],
    'ぐぁ': ['g', 'w', 'a'],
}
# svp の時間単位 (blick) を 1 tick に換算する係数: 705600000 blick / 480 tick
BLICK_PER_TICK = 1470000


def make_ust(notes: list[tuple[str, int]], tempo: float = 120) -> Ust:
    """(歌詞, 長さ[tick]) のリストから Ust を作る。BPM120 では 480 tick = 500 ms。"""
    ust = Ust()
    for lyric, length in notes:
        note = Note()
        note.lyric = lyric
        note.length = length
        ust.notes.append(note)
    ust.tempo = tempo
    return ust


def make_oto(
    alias: str,
    offset: float,
    cutoff: float,
    preutterance: float = 0,
    overlap: float = 0,
    consonant: float = 0,
) -> Oto:
    """Oto を作る。"""
    oto = Oto()
    oto.filename = WAV
    oto.alias = alias
    oto.offset = offset
    oto.overlap = overlap
    oto.preutterance = preutterance
    oto.consonant = consonant
    oto.cutoff = cutoff
    return oto


def make_label(phonemes: list[tuple[int, int, str]]) -> Label:
    """(開始, 終了, 音素) のリストから Label を作る。"""
    label = Label()
    for start, end, symbol in phonemes:
        phoneme = Phoneme()
        phoneme.start = start
        phoneme.end = end
        phoneme.symbol = symbol
        label.append(phoneme)
    return label


def oto_params(oto: Oto) -> tuple:
    """(エイリアス, 左ブランク, オーバーラップ, 先行発声, 固定範囲, 右ブランク)"""
    return (oto.alias, oto.offset, oto.overlap, oto.preutterance, oto.consonant, oto.cutoff)


def timings(otoini: OtoIni) -> list[tuple[str, float, float]]:
    """(エイリアス, 発声開始=左ブランク+先行発声, 発声終了=右ブランク絶対時刻) のリスト"""
    return [(oto.alias, oto.offset + oto.preutterance, oto.cutoff2) for oto in otoini]


def label_tuples(label: Label) -> list[tuple]:
    """Label を (開始, 終了, 音素) のリストにする。"""
    return [(p.start, p.end, p.symbol) for p in label]


def svnote(onset: int, duration: int, lyrics: str) -> dict:
    """Tick 単位で svp のノートを作る。"""
    return {
        'onset': onset * BLICK_PER_TICK,
        'duration': duration * BLICK_PER_TICK,
        'lyrics': lyrics,
    }


def make_svp(notes: list[dict], bpm: float = 120) -> dict:
    """最小限の svp の dict を作る。"""
    return {
        'time': {'tempo': [{'position': 0, 'bpm': bpm}]},
        'tracks': [{'mainGroup': {'notes': notes}}],
    }


# svp2ust ---------------------------------------------------------------------
def test_svp2ust_inserts_rests() -> None:
    """ノート間の隙間と先頭の空白に休符を挿入する。"""
    svp = make_svp([svnote(480, 480, 'あ'), svnote(960, 240, 'い'), svnote(1440, 480, 'う')])
    ust = convert.svp2ust(svp)
    assert float(ust.setting['Tempo']) == 120
    assert [(n.lyric, n.length) for n in ust.notes] == [
        ('R', 480),
        ('あ', 480),
        ('い', 240),
        ('R', 240),
        ('う', 480),
    ]


def test_svp2ust_empty() -> None:
    """ノートが無ければ空の Ust になる。"""
    assert convert.svp2ust(make_svp([])).notes == []


@pytest.mark.xfail(
    reason='svp2ust のノートにテンポが登録されず length_ms が計算できない', strict=True
)
def test_svp2ust_note_length_ms() -> None:
    """変換後のノートで ms 単位の長さを計算できる。"""
    ust = convert.svp2ust(make_svp([svnote(0, 480, 'あ')]))
    assert ust.notes[0].length_ms == pytest.approx(500)


# ust2otoini_romaji_cv --------------------------------------------------------
def test_ust2otoini_romaji_cv() -> None:
    """休符・CV・V・CCV の原音設定値を計算する。"""
    ust = make_ust([('R', 480), ('か', 480), ('あ', 240), ('ぐぁ', 480)])
    otoini = convert.ust2otoini_romaji_cv(ust, WAV, TABLE, dt=DT)
    assert all(oto.filename == WAV for oto in otoini)
    # 先頭は休符想定で左ブランク・オーバーラップ・先行発声を 0 にし、終端はノート終端のまま
    assert [oto_params(oto) for oto in otoini] == [
        ('pau', 0, 0, 0, 300, -500),
        ('k a', 300, 100, 200, 300, -700),
        ('a', 800, 0, 200, 300, -450),
        ('g w a', 1050, 100, 200, 300, -700),
    ]


def test_ust2otoini_romaji_cv_short_note() -> None:
    """短いノートでは固定範囲が右ブランクを超えない。"""
    ust = make_ust([('R', 480), ('か', 48)])  # 50 ms
    oto = convert.ust2otoini_romaji_cv(ust, WAV, TABLE, dt=DT)[1]
    assert oto.consonant == pytest.approx(250)
    assert oto.cutoff2 == pytest.approx(550)


def test_ust2otoini_romaji_cv_alias_options() -> None:
    """replace=False で歌詞を保持し、表に無い歌詞は空白で音素分割する。"""
    ust = make_ust([('R', 480), ('か', 480), ('t a', 480), ('a b c d', 480)])
    kept = convert.ust2otoini_romaji_cv(ust, WAV, TABLE, dt=DT, replace=False)
    assert [oto.alias for oto in kept][:3] == ['R', 'か', 't a']
    otoini = convert.ust2otoini_romaji_cv(ust, WAV, TABLE, dt=DT)
    assert [oto.alias for oto in otoini] == ['pau', 'k a', 't a', 'abcd']
    # 2音素はオーバーラップあり、4音素以上は1音素扱いでオーバーラップ 0
    assert [oto.overlap for oto in otoini[1:]] == [100, 100, 0]


# ust2otoini_mono -------------------------------------------------------------
def test_ust2otoini_mono() -> None:
    """子音はノート開始の dt 前から、母音はノート開始から終端まで。"""
    ust = make_ust([('R', 480), ('か', 480), ('あ', 240)])
    otoini = convert.ust2otoini_mono(ust, WAV, TABLE, dt=DT)
    assert all(oto.filename == WAV for oto in otoini)
    assert (otoini[0].alias, otoini[0].offset, otoini[0].preutterance) == ('pau', 0, 0)
    assert timings(otoini)[1:] == [('k', 400, 500), ('a', 500, 1000), ('a', 1000, 1250)]


@pytest.mark.xfail(
    reason='先頭 Oto の左ブランクを 0 にした分、右ブランクが dt 後ろにずれる', strict=True
)
def test_ust2otoini_mono_first_end() -> None:
    """先頭の休符はノート終端で終わる。"""
    ust = make_ust([('R', 480), ('あ', 480)])
    otoini = convert.ust2otoini_mono(ust, WAV, TABLE, dt=DT)
    assert otoini[0].cutoff2 == pytest.approx(500)


def test_ust2otoini_mono_three_phonemes_start() -> None:
    """3音素は子音・半母音・母音を dt ずつずらして配置する。"""
    ust = make_ust([('R', 480), ('ぐぁ', 480)])
    otoini = convert.ust2otoini_mono(ust, WAV, TABLE, dt=DT)
    assert [t[:2] for t in timings(otoini)[1:]] == [('g', 400), ('w', 500), ('a', 600)]
    assert [t[2] for t in timings(otoini)[1:3]] == [500, 600]


@pytest.mark.xfail(reason='3音素の母音の右ブランクがノート終端より 2dt 後ろになる', strict=True)
def test_ust2otoini_mono_three_phonemes_end() -> None:
    """3音素の母音はノート終端で終わる。"""
    ust = make_ust([('R', 480), ('ぐぁ', 480)])
    otoini = convert.ust2otoini_mono(ust, WAV, TABLE, dt=DT)
    assert otoini[-1].cutoff2 == pytest.approx(1000)


def test_ust2otoini_mono_unknown_lyric() -> None:
    """表に無い歌詞は空白で分割し、4音素以上はエラー。"""
    ust = make_ust([('R', 480), ('t a', 480)])
    otoini = convert.ust2otoini_mono(ust, WAV, TABLE, dt=DT)
    assert [oto.alias for oto in otoini] == ['pau', 't', 'a']
    with pytest.raises(ValueError):
        convert.ust2otoini_mono(make_ust([('a b c d', 480)]), WAV, TABLE)


# ust2otoini ------------------------------------------------------------------
@pytest.mark.parametrize(
    ('mode', 'func'),
    [('romaji_cv', convert.ust2otoini_romaji_cv), ('mono', convert.ust2otoini_mono)],
)
def test_ust2otoini_dispatch(mode: str, func: Callable[..., OtoIni]) -> None:
    """Mode に応じた変換関数の結果を返す。"""
    ust = make_ust([('R', 480), ('か', 480)])
    expected = func(ust, WAV, TABLE)
    actual = convert.ust2otoini(ust, WAV, TABLE, mode=mode)
    assert [oto_params(o) for o in actual] == [oto_params(o) for o in expected]


def test_ust2otoini_invalid_mode() -> None:
    """未対応の mode はエラー。"""
    with pytest.raises(ValueError):
        convert.ust2otoini(make_ust([('R', 480)]), WAV, TABLE, mode='vcv')


@pytest.mark.xfail(reason='mode="mono" のとき dt が ust2otoini_mono に渡されない', strict=True)
def test_ust2otoini_mono_dt() -> None:
    """mode="mono" でも dt が反映される。"""
    ust = make_ust([('R', 480), ('か', 480)])
    expected = convert.ust2otoini_mono(ust, WAV, TABLE, dt=50)
    actual = convert.ust2otoini(ust, WAV, TABLE, mode='mono', dt=50)
    assert [oto_params(o) for o in actual] == [oto_params(o) for o in expected]


# otoini2label ----------------------------------------------------------------
@pytest.mark.parametrize('mode', ['auto', 'mono'])
def test_otoini2label_mono(mode: str) -> None:
    """先行発声位置を発声開始とし、ms を 100ns 単位に換算する。空エイリアスは無視。"""
    otoini = OtoIni(
        [
            make_oto('pau', 0, -500),
            make_oto('a', 400, -600, preutterance=100),
            make_oto('', 1000, -100),
        ]
    )
    label = convert.otoini2label(otoini, mode=mode)
    assert label_tuples(label) == [(0, 5000000, 'pau'), (5000000, 10000000, 'a')]


@pytest.mark.parametrize('mode', ['auto', 'romaji_cv'])
def test_otoini2label_romaji_cv(mode: str) -> None:
    """CV エイリアスは子音をオーバーラップ、母音を先行発声から開始する。"""
    otoini = OtoIni(
        [
            make_oto('pau', 0, -500),
            make_oto('k a', 300, -700, preutterance=200, overlap=100, consonant=300),
            make_oto('pau', 800, -700, preutterance=200),
        ]
    )
    label = convert.otoini2label(otoini, mode=mode)
    assert label_tuples(label) == [
        (0, 4000000, 'pau'),
        (4000000, 5000000, 'k'),
        (5000000, 10000000, 'a'),
        (10000000, 15000000, 'pau'),
    ]


def test_otoini2label_invalid_mode() -> None:
    """未対応の mode はエラー。"""
    with pytest.raises(ValueError):
        convert.otoini2label(OtoIni([make_oto('a', 0, -100)]), mode='vcv')


@pytest.mark.xfail(
    reason='末尾が複数音素の CV だと最後の音素の終了時刻が開始時刻と同じになる', strict=True
)
def test_otoini2label_romaji_cv_last_end() -> None:
    """末尾が CV でも最後の母音は右ブランクで終わる。"""
    otoini = OtoIni(
        [
            make_oto('pau', 0, -500),
            make_oto('k a', 300, -700, preutterance=200, overlap=100, consonant=300),
        ]
    )
    assert convert.otoini2label(otoini).data[-1].end == 10000000


# label2otoini ----------------------------------------------------------------
def test_label2otoini() -> None:
    """各音素を左ブランク=開始、右ブランク=終了の Oto にする。"""
    label = make_label([(0, 5000000, 'pau'), (5000000, 6000000, 'k')])
    otoini = convert.label2otoini(label, WAV)
    assert all(oto.filename == WAV for oto in otoini)
    assert [oto_params(oto) for oto in otoini] == [
        ('pau', 0, 0, 0, 500, -500),
        ('k', 500, 0, 0, 100, -100),
    ]


def test_label2otoini_empty() -> None:
    """空のラベルは空の OtoIni になる。"""
    assert len(convert.label2otoini(Label(), WAV)) == 0


# 往復変換 --------------------------------------------------------------------
def test_label_otoini_roundtrip() -> None:
    """Label → OtoIni → Label で元に戻る。"""
    phonemes = [(0, 5000000, 'pau'), (5000000, 6234567, 'k'), (6234567, 10000000, 'a')]
    label = convert.otoini2label(convert.label2otoini(make_label(phonemes), WAV))
    assert label_tuples(label) == phonemes


def test_otoini_label_roundtrip() -> None:
    """OtoIni → Label → OtoIni → Label で発声区間が保たれる。"""
    ust = make_ust([('R', 480), ('か', 480), ('ぐぁ', 240), ('R', 480)])
    label = convert.otoini2label(convert.ust2otoini_romaji_cv(ust, WAV, TABLE, dt=DT))
    otoini = convert.label2otoini(label, WAV)
    assert timings(otoini) == [(p.symbol, p.start / 10000, p.end / 10000) for p in label]
    assert label_tuples(convert.otoini2label(otoini)) == label_tuples(label)
