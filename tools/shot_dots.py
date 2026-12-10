#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""점음표·점쉼표 확대 확인용 스크린샷 — 과/단계를 골라 악보만 크게 찍는다."""
import os, sys
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
TAG = os.environ.get("TAG", "v7")
JOBS = os.environ.get("JOBS", "10:0,11:0,9:8,21:0").split(",")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 360, "height": 760}, device_scale_factor=3)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///workspace/work/beat-practice-web/index.html")
    pg.wait_for_timeout(350)
    pg.click("#coverStart")
    pg.wait_for_timeout(250)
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
        pg.wait_for_timeout(250)
        meta = pg.evaluate("() => { const c = window.__rb.cur(); return [c.lesson.no, c.item.no, c.item.title]; }")
        name = "%s-l%s-%s" % (TAG, meta[0], str(meta[1]).replace(' ', '').replace('‑', '-'))
        pg.locator("#scoreWrap").screenshot(path=os.path.join(OUT, name + "-score.png"))
        pg.screenshot(path=os.path.join(OUT, name + ".png"))
        print(name, meta)
    print("errors", errs)
    b.close()
