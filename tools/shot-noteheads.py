#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""음표 머리 크기 확인용 — 21과·10과 연습 화면과 악보 한 줄씩 저장."""
import os
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
SRC = "file:///workspace/work/beat-practice-web/index.html"
JOBS = [(21, 0, 'v5-l21'), (10, 0, 'v5-l10'), (5, 0, 'v5-l5'), (2, 0, 'v5-l2')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 360, "height": 760}, device_scale_factor=3)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(SRC)
    pg.wait_for_timeout(400)
    pg.click("#coverStart")
    pg.wait_for_timeout(300)
    for ln, idx, tag in JOBS:
        i = pg.evaluate("""([ln, idx]) => { const P=window.__rb.pages; let l=[];
            P.forEach((p,i)=>{ if(p.lesson.no===ln) l.push(i); }); return l[Math.min(idx,l.length-1)]; }""", [ln, idx])
        pg.evaluate("n => window.__rb.go(n)", i)
        pg.wait_for_timeout(350)
        pg.locator("#scoreWrap").screenshot(path=f"{OUT}/{tag}-score.png")
        pg.screenshot(path=f"{OUT}/{tag}.png")
        for si, el in enumerate(pg.query_selector_all("#scoreWrap svg.sys")[:3]):
            el.screenshot(path=f"{OUT}/zoom-{tag}-s{si}.png")
    print("errs", errs)
    b.close()
