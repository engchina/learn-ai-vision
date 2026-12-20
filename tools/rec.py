#!/usr/bin/env python3
"""端末のコマンドを実行し、出力を検証記録（verification/logs/LOG.json）の手順 STEP に残す。

本文には `<!-- result LOG STEP -->` の印を置き、tools/fill_results.py が書き込みます。
出力に出た秘密の値は、Git の外の .lab/mask.json（[["実際の値", "<置き換え字>"], ...]）で置き換えてから残します。

    python3 tools/rec.py ch02 3 -- 'docker ps --filter name=aiv-book'
"""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASK = ROOT / ".lab" / "mask.json"
# 記録に残さない値の形（.lab/mask.json に無くても置き換える）
PATTERNS = [(re.compile(r"aiv-agent-[A-Za-z0-9_\-]{8,}"), "<AGENT_CREDENTIAL>"),
            (re.compile(r"sk-aiv-[A-Za-z0-9_\-]{8,}"), "<SPACE_KEY>"),
            (re.compile(r"\b(aiv_[A-Za-z0-9_\-]{12,})"), "<KEY>"),
            (re.compile(r"(?i)(token|secret|password)(\"?\s*[:=]\s*\"?)[^\s\",]{8,}"), r"\1\2<SECRET>")]


# 本書用の HOME（.lab/home）で aiv と Agent を動かし、作者のふだんの設定に触れない
PRELUDE = f"export HOME={ROOT}/.lab/home PATH={ROOT}/.lab/home/.local/bin:/root/miniconda3/bin:/usr/local/bin:/usr/bin:/bin:/root/.local/bin; "


def mask(text):
    if MASK.exists():
        for value, repl in json.loads(MASK.read_text(encoding="utf-8")):
            text = text.replace(value, repl)
    for pattern, repl in PATTERNS:
        text = pattern.sub(repl, text)
    return text


def main():
    log, step, cmd = sys.argv[1], sys.argv[2], " ".join(sys.argv[sys.argv.index("--") + 1:])
    run = subprocess.run(["bash", "-c", PRELUDE + cmd], capture_output=True, text=True, cwd=ROOT / ".lab")
    out = mask((run.stdout + run.stderr).rstrip())
    path = ROOT / "verification" / "logs" / f"{log}.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"steps": {}}
    data["steps"][step] = {"command": mask(cmd), "exit": run.returncode,
                           "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                           "pages": [{"text": out}]}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out)
    print(f"[exit {run.returncode}] -> {path.relative_to(ROOT)} step {step}")


if __name__ == "__main__":
    main()
