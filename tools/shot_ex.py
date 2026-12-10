#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""지정한 과·단계를 크게 찍어 갈고리·조판을 눈으로 본다.
   사용: python3 tools/shot_ex.py [태그접두] [과:단계번호, ...]
"""
import sys, os
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
TAG = sys.argv[1] if len(sys.argv) > 1 else "ex"
JOBS = sys.argv[2] if len(sys.argv) > 2 else "9:1,12:1,6:13,13:1"
ZOOM = float(os.environ.get("ZOOM", "4"))
W = int(os.environ.get("W", "360"))
H = int(os.environ.get("H", "740"))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=ZOOM)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///workspace/work/beat-practice-web/index.html")
    pg.wait_for_timeout(400)
    if pg.is_visible("#cover"):
        pg.click("#coverStart"); pg.wait_for_timeout(250)
    for job in JOBS.split(","):
        ln, si = job.split(":")
        idx = pg.evaluate("""([ln, si]) => {
          const P = window.__rb.pages; let l = [];
          P.forEach((p,i)=>{ if (p.lesson.no === +ln) l.push(i); });
          return l[Math.min(+si, l.length-1)];
        }""", [ln, si])
        pg.evaluate("n => window.__rb.go(n)", idx)
        pg.wait_for_timeout(260)
        pg.locator("#scoreWrap").screenshot(path=f"{OUT}/{TAG}-{ln}-{si}.png")
    print("errors", errs)
    b.close()
