#!/usr/bin/env python3
"""撮影用の VS Code（CDP のポート 9334）に Playwright でつなぎ、ワークベンチを撮る（learn-graph の shoot.py と同じ方法）。

表示を CSS 1426x1070・拡大率 1.1 に固定するので、ウィンドウの大きさに関係なく 1568x1177 の PNG になります。
撮影用の VS Code は、ふだんの VS Code と分けて次のように起動します（拡張は共通の場所のものを使う）。

    Code.exe --user-data-dir <撮影用のディレクトリ> --remote-debugging-port=9334 --remote-allow-origins=* <フォルダー>

CDP は表示の固定と撮影だけに使い、VS Code の操作（クリック・キー入力）はしません。

使い方:
    uv run --with playwright --with pillow python tools/vshoot.py tabs             # ウィンドウの一覧
    uv run --with playwright --with pillow python tools/vshoot.py shot ch07/01_reload [番号]
"""
import base64
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

W, H, DPR = 1426, 1070, 1.1
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        ctx = p.chromium.connect_over_cdp("http://127.0.0.1:9334").contexts[0]
        pages = [x for x in ctx.pages if "workbench" in x.url]
        if cmd == "tabs":
            for i, x in enumerate(pages):
                print(i, x.title())
            return
        pg = pages[int(args[1]) if len(args) > 1 else 0]
        s = ctx.new_cdp_session(pg)
        s.send("Emulation.setDeviceMetricsOverride", {"width": W, "height": H, "deviceScaleFactor": DPR, "mobile": False})
        pg.wait_for_timeout(2500)  # ワークベンチが新しい大きさで描き直すのを待つ
        out = os.path.join(ROOT, "raw", "clean", args[0] + ".png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(base64.b64decode(s.send("Page.captureScreenshot", {"format": "png"})["data"]))
        Image.open(out).crop((0, 0, 1568, 1177)).save(out)  # 1426x1.1 は 1569 px になるので 1568 に切る
        s.send("Emulation.clearDeviceMetricsOverride")
        print(out)


if __name__ == "__main__":
    main()
