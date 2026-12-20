# 这个仓库的工作规则

日文的 AI Vision（antgroup/ai-vision）动手教材（B5 PDF 版）。写法沿用 learn-graph。设计在 `design/`。作者本机的实验环境笔记在 `.lab/NOTES.md`（Git 之外）。

## 沟通

- 对作者用中文汇报。书的正文、设计文档用日文写。
- 只有作者能做的操作（登录、密码、批准、付费的决定、computer-use 的许可）留给作者，先把其他能做的做完。

## 写法

- 只写在实机（本书用实例 `aiv-book`）上确认过的结果；没试过的写「確かめていません」。数值和 `data/answers.json`、`verification/logs/` 对照。
- 名称沿用 `design/02-シナリオとデータ.md` 里定下的名字。
- 章的结构：依頼 → この章の前提 → この章で行うこと → `## Step N` → まとめ。图注 `*図 N-M　…。①…*`，图名 `images/chNN/NN_name.png`。
- 终端输出用 `tools/rec.py` 记录，用 `<!-- result LOG STEP -->` 嵌入，不手抄。

## 机密和截图

- 正文、设计、图里不出现：实际端口和路径（5175・4319・`/u01/...`，换成 5174・4318・`/home/aoi`）、用户 ID・Space ID・Agent UUID・SpaceKey・招待链接的 token・主机名。日志由 `.lab/mask.json` 替换，图在 `tools/annotations/chNN.json` 的 masks 里打码。
- 不碰作者平时用的 `aiv-all-in-one`（容器・卷）、`~/.claude`・`~/.codex`・`~/.aivision`。`aiv` 和 Agent 一律在 `HOME=.lab/home` 下运行。

## 构建与检查

- `python3 tools/annotate.py` → `python3 tools/fill_results.py` → `python3 tools/check.py` → `python3 tools/fill_results.py --check` → `uv run --with markdown --with playwright python tools/publish.py`。
- `design/01-章立て.md` 的图名和章文件保持一致。
