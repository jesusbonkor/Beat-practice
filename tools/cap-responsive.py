#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""삼성 인터넷 대응 확인용 — 여러 화면 크기에서 표지·연습 화면을 찍는다.
글자 크게(1.35배)까지 흉내 내어 본다."""
import os
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
SRC = "file:///workspace/work/beat-practice-web/index.html"
JOBS = [(280, 560, 'm280'), (360, 760, 'm360'), (500, 235, 'm500'), (385, 162, 'm385')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    for w, h, tag in JOBS:
        for z in (1.0, 1.35):
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(SRC)
            pg.wait_for_timeout(350)
            if z != 1.0:
                pg.evaluate("""(z) => { document.querySelectorAll('*').forEach(el=>{
                    const fs = parseFloat(getComputedStyle(el).fontSize);
                    if (fs) el.style.fontSize = (fs*z).toFixed(1)+'px'; }); }""", z)
                pg.wait_for_timeout(220)
            zt = '' if z == 1.0 else '-z'
            pg.screenshot(path=f"{OUT}/new-{tag}{zt}-cover.png")
            pg.click("#coverStart")
            pg.wait_for_timeout(350)
            pg.screenshot(path=f"{OUT}/new-{tag}{zt}-practice.png")
            if errs:
                print(tag, z, errs)
            pg.close()
    b.close()
print("ok")
