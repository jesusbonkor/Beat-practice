#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""16분음표·빔이 있는 화면을 크게 찍어 기둥·빔·머리 이음새를 본다."""
import os
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 360, "height": 760}, device_scale_factor=5)
    pg.goto("file:///workspace/work/beat-practice-web/index.html")
    pg.wait_for_timeout(400)
    pg.click("#coverStart")
    pg.wait_for_timeout(300)
    for ln in (11, 12, 16):
        idx = pg.evaluate("""(ln) => { const P=window.__rb.pages; let l=[];
            P.forEach((p,i)=>{ if(p.lesson.no===ln) l.push(i); }); return l[0]; }""", ln)
        pg.evaluate("n => window.__rb.go(n)", idx)
        pg.wait_for_timeout(300)
        pg.locator("#scoreWrap").screenshot(path=f"{OUT}/zoom2-l{ln}.png")
    b.close()
print("ok")
