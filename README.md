# 手を動かして学ぶ Ant AI Vision

**しおかぜ運輸の Agent の実行を、Trace・費用・診断でたどる日本語ハンズオン**

**📕 PDF をダウンロード：[learn-ai-vision-ja.pdf](https://github.com/engchina/learn-ai-vision/raw/main/book/learn-ai-vision-ja.pdf)**（B5 判・189 ページ・約 15 MB。GitHub の画面で見るときは [book/learn-ai-vision-ja.pdf](book/learn-ai-vision-ja.pdf)）

📝 教材の紹介記事（Qiita）：[しおかぜ運輸で学ぶ Ant AI Vision：Claude Code・Codex・自作 Agent の実行を Trace でたどる全 24 章のハンズオン「learn-ai-vision」を公開しました](https://qiita.com/engchina/items/ccb9e6145e2d14d98ed5)

全 24 章です。手順と結果は、2026 年 12 月に Ant AI Vision v0.7.1 の All-in-One（WSL2 の Ubuntu の Docker）で確かめたものです。画面の表示や Agent の回答は、版や時期によって変わることがあります。構成と規約は [design/](design/README.md) にあります。

## はじめに

架空の物流会社「しおかぜ運輸」の開発チームに配属された **あなた** が主人公です。チームは Claude Code と Codex で運賃計算のライブラリを保守し、Python で配送問い合わせの Agent を作っています。開発リーダーの汐見さんから届く「Agent が何をしたのかを確かめたい」という依頼を、Ant AI Vision で一つずつ解いていきます。

AI Vision は、Agent の実行を観測するための OSS（Apache License 2.0）です。本書では、自分のマシンに All-in-One を立て、Claude Code・Codex（CLI と VS Code の拡張）と、Langfuse SDK で作った自作の Agent から記録を集めます。集めた記録を、Trace の一覧・詳細・比較・Session、ダッシュボードとモデル料金、`aiv` CLI の照会、診断器と診断タスクで読み、最後にチームで使う形に移します。

登場する会社・人物・料金・荷物は、すべて架空です。

## 本書の使い方

章を順に進めてください。各章の最初の「この章の前提」に、前の章までに作っておくものを名前で書きます。図の赤い枠と番号は、本書で書き加えた注目箇所で、本文の番号と対応しています。端末の実行結果は、作者の環境で実行した記録（`verification/logs/`）から書き込んだものです。

## 本書の環境

Linux（作者は Windows 11 の WSL2 の Ubuntu 22.04）の Docker に、AI Vision の All-in-One v0.7.1 を立てます。モデルの料金がかかるのは、Claude Code と Codex を動かす章（第5〜7章、第23章）だけです。詳しくは [design/03-環境と前提.md](design/03-環境と前提.md) にあります。

## 目次

**第 1 部　環境を用意する**

- [第1章　Agent の実行を観測するとは何かを知る（解説）](course/01-setup/ch01.md)
- [第2章　All-in-One を立てて起動を確かめる](course/01-setup/ch02.md)
- [第3章　アカウントを作り、デモサンプルを取り込む](course/01-setup/ch03.md)
- [第4章　aiv CLI を入れ、ログインしてクエリキーを作る](course/01-setup/ch04.md)

**第 2 部　Agent をつなぐ**

- [第5章　Claude Code をつなぎ、最初の Trace を見る](course/02-connect/ch05.md)
- [第6章　Codex をつなぎ、hook を信頼する](course/02-connect/ch06.md)
- [第7章　VS Code の Claude Code・Codex 拡張で使う](course/02-connect/ch07.md)
- [第8章　自作の Agent を Langfuse SDK でつなぐ](course/02-connect/ch08.md)

**第 3 部　Trace を読む**

- [第9章　一覧で絞り込み、目当ての Trace を探す](course/03-traces/ch09.md)
- [第10章　Trace の詳細で呼び出しを読む](course/03-traces/ch10.md)
- [第11章　長い Trace で条件を組み合わせる](course/03-traces/ch11.md)
- [第12章　2 つの Trace を比べる](course/03-traces/ch12.md)
- [第13章　Session で会話を振り返る](course/03-traces/ch13.md)
- [第14章　MCP・Skill・メモリ・判断の記録を見る](course/03-traces/ch14.md)

**第 4 部　使用量と費用を見る**

- [第15章　ダッシュボードで使用量の推移を読む](course/04-usage/ch15.md)
- [第16章　モデル料金を補い、費用を確かめる](course/04-usage/ch16.md)
- [第17章　aiv query で照会し、書き出す](course/04-usage/ch17.md)

**第 5 部　診断して直す**

- [第18章　組み込みの診断器でツールの失敗を見つける](course/05-diagnosis/ch18.md)
- [第19章　品質ダッシュボードを読み、BadCase をレビューする](course/05-diagnosis/ch19.md)
- [第20章　自作のルール診断器を作る](course/05-diagnosis/ch20.md)
- [第21章　作った診断器で複数の Trace をまとめて診断する](course/05-diagnosis/ch21.md)

**第 6 部　チームで運用する**

- [第22章　チームスペースを作り、メンバーを招く](course/06-team/ch22.md)
- [第23章　Privacy モードで内容を残さない](course/06-team/ch23.md)
- [第24章　データを残して停止・再作成する](course/06-team/ch24.md)

## ライセンス

Ant AI Vision は Apache License 2.0 で公開されています（[antgroup/ai-vision](https://github.com/antgroup/ai-vision)）。本書の演習データとコードは、本書のために作ったものです。
