#!/usr/bin/env python3
"""本書用の AI Vision（http://127.0.0.1:5175）を、撮影用の Chromium で開いて撮る。

learn-oracle-graph は Windows の Chrome に CDP でつないで撮りましたが、本書の画面はすべて
WSL の中で動く AI Vision なので、Playwright の Chromium を WSL の中で動かします。
プロファイル（ログインの状態）は Git の外の .lab/chrome に残ります。

表示は CSS 1426x1070・拡大率 1.1・日本語・Asia/Tokyo に固定し、1568x1177 の PNG に切ります
（design/04「図の撮り方」）。

使い方（ほかのスクリプトから）:
    from shoot import session, shot
    with session() as page:
        page.goto(URL + "/traces")
        shot(page, "ch08/01_trace-list")       # raw/clean/ch08/01_trace-list.png

端末から:
    uv run --with playwright --with pillow python tools/shoot.py goto /traces ch08/01_trace-list
"""
import contextlib
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

W, H, DPR = 1426, 1070, 1.1
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("AIV_BOOK_URL", "http://127.0.0.1:5175")
PROFILE = os.path.join(ROOT, ".lab", "chrome")


@contextlib.contextmanager
def session(headless=True):
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE, headless=headless, viewport={"width": W, "height": H}, device_scale_factor=DPR,
            locale="ja-JP", timezone_id="Asia/Tokyo", args=["--no-sandbox", "--lang=ja-JP"])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            yield page
        finally:
            ctx.close()


def shot(page, name, wait=1500):
    page.wait_for_timeout(wait)
    out = os.path.join(ROOT, "raw", "clean", name + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    page.screenshot(path=out)
    Image.open(out).crop((0, 0, 1568, 1177)).save(out)  # 1426x1.1 は 1569 px になるので規約の 1568 に切る
    print(out)
    return out


if __name__ == "__main__":
    cmd, path = sys.argv[1], sys.argv[2]
    with session() as pg:
        pg.goto(URL + path, wait_until="networkidle")
        print(pg.url, "|", pg.title())
        if len(sys.argv) > 3:
            shot(pg, sys.argv[3], wait=3000)
