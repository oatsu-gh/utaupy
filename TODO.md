# TODO

---

Written by human ↓ (Do note edit)

---

- ruff, ty でコードチェックを行い、エラーと警告をすべて修正してください。
- 

---

Written by Agents ↓ (OK to edit)

---

## ruff / ty 修正 (2026-12-05)

- [X] uv に dev 依存 ruff, ty を追加
- [X] `ruff check --fix` と `ruff format` を適用 (978 → 711 件)
- [x] 手動修正 (サブエージェント 5 体で分担)
- [x] 全体で ruff check, ruff format --check, ty check がクリーン
- [x] utau.py `get_oto`: suffix_exists=True で alias 未定義 → 歌詞をそのままエイリアスに
- [x] utau.py `get_oto`: OtoIni (UserList) を辞書扱いしていた → alias で線形検索 (oto2lab が OtoIni をリストとして使うため OtoIni 側を優先)
- [x] utau.py `PrefixMap`: 空白区切りで suffix 先頭の空白や prefix 列が壊れていた → タブ区切りに修正、prefix にも対応
