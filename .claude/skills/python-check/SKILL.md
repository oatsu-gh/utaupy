---
name: python-check
description: Python のタスク完了時に ruff check / ty / pytest を実行し、警告とエラーをすべて解決する。Python コードを作成・編集する作業の最後に必ず使う。
---

# python-check

Python のタスクが終わったら、対象 project に対して以下を実行し、警告とエラーがなくなるまで修正を繰り返す。

## 手順

1. 対象 project (例: `wavehax`, `nnsvs`, `Python-Wrapper-for-Llsm2-Vocoder`) を決める。コマンドはルート (`nnsvs_related`) の uv 環境で実行する。

   ```bash
   uv run ruff check <project>
   uv run ruff format --check <project>
   uv run ty check <project>
   uv run pytest <project>
   ```

2. 問題を修正する。
   - まず `uv run ruff check --fix <project>` と `uv run ruff format <project>` で自動修正する。
   - 残りは手で直す。ルールを無効化する `# noqa` や `# ty: ignore` は最終手段とし、使う場合は理由をコメントに残す。
   - 入手したライブラリ (nnsvs, wavehax, pyllsm2 など) の修正は、機能を変えず最小限にする。
3. 手順 1 を再実行し、すべて通ることを確認する。
4. 結果 (実行したコマンド、修正内容、残った問題とその理由) を報告する。

## 注意

- ruff の設定は `~/.config/ruff/ruff.toml` (global) を使う。例外として `nnsvs/pyproject.toml` は global を `extend` し、88 文字・ダブルクォートを維持する。
- テストが存在しない、または依存関係不足で実行できない場合は、そのことを明記して報告する。
