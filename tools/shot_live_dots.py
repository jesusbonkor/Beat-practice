#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트에서 점음표·점쉼표를 실제로 찍어 본다."""
import os
from playwright.sync_api import sync_playwright

os.environ.setdefault('LD_LIBRARY_PATH',
                      '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
URL = "https://jesusbonkor.github.io/Beat-practice/"
JOBS = os.environ.get("JOBS", "10:0,11:0,9:점4분쉼표").split(",")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 360, "height": 760}, device_scale_factor=3)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(400)
    print("score.js ver:", pg.evaluate("() => [...document.scripts].map(s => s.src).filter(s => s.includes('score.js'))"))
    pg.click("#coverStart")
    pg.wait_for_timeout(300)
    for job in JOBS:
        ln, idx = job.split(":", 1)
        if idx.isdigit():
            i = pg.evaluate("""([ln, idx]) => {
              const P = window.__rb.pages; let list = [];
              P.forEach((p, i) => { if (p.lesson.no === +ln) list.push(i); });
              return list[Math.min(+idx, list.length - 1)];
            }""", [ln, idx])
        else:
            i = pg.evaluate("""([ln, q]) => {
              const P = window.__rb.pages;
              for (let i = 0; i < P.length; i++) {
                const p = P[i];
                if (p.lesson.no === +ln && (p.item.title || '').indexOf(q) >= 0) return i;
              }
              return -1;
            }""", [ln, idx])
        pg.evaluate("n => window.__rb.go(n)", i)
        pg.wait_for_timeout(300)
        meta = pg.evaluate("() => { const c = window.__rb.cur(); return [c.lesson.no, c.item.title]; }")
        name = "live-dot-l%s" % meta[0]
        pg.locator("#scoreWrap").screenshot(path=os.path.join(OUT, name + "-score.png"))
        print(name, meta)
    print("errors", errs)
    b.close()
