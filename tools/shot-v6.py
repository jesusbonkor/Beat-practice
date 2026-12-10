#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v6 확인용 스크린샷 — 21과(오선)·10과(단선) 연습 화면, 280×480 표지, 360×510 연습."""
import os
from playwright.sync_api import sync_playwright

os.environ.setdefault('LD_LIBRARY_PATH',
                      '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
SRC = "file:///workspace/work/beat-practice-web/index.html"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])

    # 21과(오선) · 10과(단선 리듬보) 연습 화면
    ctx = b.new_context(viewport={"width": 360, "height": 760}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(SRC); pg.wait_for_timeout(400)
    pg.click("#coverStart"); pg.wait_for_timeout(300)
    for ln, name in [(21, 'v6-l21'), (10, 'v6-l10')]:
        i = pg.evaluate("""(ln) => { const P=window.__rb.pages; return P.findIndex(p=>p.lesson.no===ln); }""", ln)
        pg.evaluate("n => window.__rb.go(n)", i); pg.wait_for_timeout(350)
        pg.screenshot(path="%s/%s.png" % (OUT, name))
        pg.locator("#scoreWrap").screenshot(path="%s/%s-score.png" % (OUT, name))
    print('errors', errs)
    ctx.close()

    # 280×480 표지 — 삼성 인터넷 세로 모드 (글자 1.5배 포함)
    for z, suf in [(1.0, ''), (1.5, '-z15')]:
        ctx = b.new_context(viewport={"width": 280, "height": 480}, device_scale_factor=3, locale="ko-KR")
        pg = ctx.new_page(); pg.goto(SRC); pg.wait_for_timeout(400)
        if z != 1.0:
            pg.evaluate("""(z) => { document.querySelectorAll('*').forEach(el => {
                const fs = parseFloat(getComputedStyle(el).fontSize);
                if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px'; }); }""", z)
            pg.wait_for_timeout(300)
        pg.screenshot(path="%s/v6-cover-280x480%s.png" % (OUT, suf))
        ctx.close()

    # 360×510 연습 화면 — 삼성 인터넷 세로 모드
    for z, suf in [(1.0, ''), (1.5, '-z15')]:
        ctx = b.new_context(viewport={"width": 360, "height": 510}, device_scale_factor=3, locale="ko-KR")
        pg = ctx.new_page(); pg.goto(SRC); pg.wait_for_timeout(400)
        if z != 1.0:
            pg.evaluate("""(z) => { document.querySelectorAll('*').forEach(el => {
                const fs = parseFloat(getComputedStyle(el).fontSize);
                if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px'; }); }""", z)
            pg.wait_for_timeout(300)
        pg.click("#coverStart"); pg.wait_for_timeout(400)
        pg.locator("#scoreWrap").screenshot(path="%s/v6-practice-360x510%s-score.png" % (OUT, suf))
        pg.screenshot(path="%s/v6-practice-360x510%s.png" % (OUT, suf))
        ctx.close()

    b.close()
    print('done')
