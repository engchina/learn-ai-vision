# 作業の引き継ぎ（2026-12-20）

このリポジトリは 0 から書き直した版です（旧稿は使っていない）。作業の規則は `CLAUDE.md`、設計は `design/`。

## 実験環境（Git の外）

- 本書用インスタンス：コンテナー `aiv-book`（Web http://127.0.0.1:5175、OTLP 4319、ボリューム `aiv-book-data`）。v0.7.1、`.lab/install/` のインストーラーで立てた
- アカウント：湊 あおい / `aoi@example.com`、パスワードは `.lab/password`
- `aiv` と Agent：`HOME=.lab/home`（`tools/rec.py` が自動で設定）。Claude Code の認証は `.lab/home/.claude/.credentials.json`（作者の認証へのシンボリックリンク）
- 演習リポジトリの作業コピー：`/u01/workspace/aiv-book-lab/shiokaze-fare`（monorepo の外。中に置くと monorepo の AGENTS.md が Agent に読まれる）
- 記録：`python3 tools/rec.py LOG STEP -- 'command'` → `verification/logs/LOG.json`、値の置き換えは `.lab/mask.json`
- 撮影：`cd .lab && uv run -q --with playwright --with pillow python step.py /path "click:文字" shot:chNN/NN_name text`（`.lab/s.py` `.lab/step.py`）。元画像は `raw/clean/`

## 分かったこと

- `claude -p` で許可していないツールを使おうとすると、Turn が `Turn 1 (Cancelled)`・ERROR になる。`--allowedTools Read Glob Grep Bash` で実行する
- Claude Code の入力の system-reminder に、ログインアカウントのメールが入る（図ではモザイク）
- `aiv trace delete` は個人スペースの所有者でも HTTP 403（v0.7.1）
- VS Code の扱い：Codex 拡張は `~/.codex`、Claude Code 拡張は `~/.claude` を CLI と共有する。作者の環境では Reload Window → hook の信頼 → タスクで Codex の Trace が届いた（ふだんのインスタンス）

## 進み具合

- 第1〜6章、第8〜24章：本文・図・記録が揃い、`tools/check.py` と `fill_results.py --check` が通る。PDF は 171 ページ
- 第7章（VS Code の Claude Code・Codex 拡張）：執筆済み（2026-12-20）。VS Code の図は撮影用の VS Code（--user-data-dir C:\Users\<作者>\work\vscode-book、CDP 9334）を tools/vshoot.py で撮る。Windows の Codex は Windows 版 aiv（--config-dir で D ドライブの実体を指定）で aiv-book に接続済み。Step 5（WSL）の Trace は作者のふだんの AI Vision に届いたもので、本文はそのことをメモに書いている
- 本書用インスタンスに、業務スペース `しおかぜ開発`（第22章）と自作の診断器 `最後の pytest の結果`（第20章）を作った。第24章で `aiv-book` を同じボリュームで作り直した
