#!/bin/sh
# PostToolUse hook: 編集されたファイルを自動で lint / format する。
#   *.py: ruff check --fix → ruff format。残った違反は stderr + exit 2 で Claude に通知する。
#   *.md: prettier --write
# ruff の設定はファイル位置から解決される (nnsvs は nnsvs/pyproject.toml, 他は global)。

# venv の実行ファイルは Windows では Scripts/、それ以外では bin/ にある
bin="$CLAUDE_PROJECT_DIR/.venv/Scripts"
[ -d "$bin" ] || bin="$CLAUDE_PROJECT_DIR/.venv/bin"
export PATH="$bin:$PATH"
# JSON でエスケープされた \\ を \ に戻す (Windows パス対策)
file=$(sed -n 's/.*"file_path" *: *"\([^"]*\)".*/\1/p' | sed 's/\\\\/\\/g')
[ -f "$file" ] || exit 0

case "$file" in
*.py)
	ruff check --fix --quiet "$file" >/dev/null 2>&1
	ruff format --quiet "$file" >/dev/null 2>&1
	if ! out=$(ruff check --output-format=concise --quiet "$file" 2>&1); then
		printf '%s に未解決の問題があります:\n%s\n' "$file" "$out" >&2
		exit 2
	fi
	;;
*.md)
	npx --yes prettier@3 --write --log-level=warn "$file" >/dev/null || exit 1
	;;
esac
exit 0
