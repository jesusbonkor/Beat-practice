#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트(깃허브 페이지)를 실제로 열어 화면을 찍고 오류를 본다."""
import os
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
URL = "https://jesusbonkor.github.io/Beat-practice/"
JOBS = [(280, 560, 'live280'), (385, 162, 'live385'), (500, 235, 'live500')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    for w, h, tag in JOBS:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(900)
        for z in (1.0, 1.35):
            if z != 1.0:
                pg.evaluate("""(z) => { document.querySelectorAll('*').forEach(el=>{
                    const fs = parseFloat(getComputedStyle(el).fontSize);
                    if (fs) el.style.fontSize = (fs*z).toFixed(1)+'px'; }); }""", z)
                pg.wait_for_timeout(250)
            zt = '' if z == 1.0 else '-z'
            pg.screenshot(path=f"{OUT}/{tag}{zt}-cover.png")
        print(tag, "errs", errs)
        pg.close()
    b.close()
