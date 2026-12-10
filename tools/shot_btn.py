#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""단추 크기·악보 자리 재기 — 세로 화면 여러 크기에서 단추 높이와 악보 칸 높이를 잰다.

사용: python3 tools/shot_btn.py [before|after]
"""
import os, sys, json
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
SRC = "file:///workspace/work/beat-practice-web/index.html"
TAG = sys.argv[1] if len(sys.argv) > 1 else "now"
SIZES = [(360, 740), (360, 760), (280, 560), (320, 640), (390, 844)]

MEASURE = r"""
() => {
  const r = id => { const e = document.getElementById(id); if (!e) return null;
    const b = e.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; };
  const sw = document.getElementById('scoreWrap').getBoundingClientRect();
  const out = {
    play: r('playBtn'), rep: r('repBtn'), seg: r('bpmSeg'), metro: r('metroBtn'),
    prev: r('prevBtn'), next: r('nextBtn'), inst: r('instChip'), guide: r('openGuide'),
    top: r('topbar'), stages: r('stages'), checks: r('checks'),
    score: [Math.round(sw.width), Math.round(sw.height)],
    docH: document.documentElement.scrollHeight, winH: innerHeight
  };
  const bar = document.querySelector('#stages button');
  out.stageBtn = bar ? [Math.round(bar.getBoundingClientRect().width), Math.round(bar.getBoundingClientRect().height)] : null;
  const chk = document.querySelector('#checks button');
  out.checkBtn = chk ? [Math.round(chk.getBoundingClientRect().width), Math.round(chk.getBoundingClientRect().height)] : null;
  const tb = document.querySelector('#topbar .tb-btn');
  out.tbBtn = tb ? [Math.round(tb.getBoundingClientRect().width), Math.round(tb.getBoundingClientRect().height)] : null;
  return out;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    for (W, H) in SIZES:
        for z in (1.0, 1.35):
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
            pg.goto(SRC)
            pg.wait_for_timeout(400)
            if z != 1.0:
                pg.evaluate("""(z) => { document.querySelectorAll('*').forEach(el => {
                    const fs = parseFloat(getComputedStyle(el).fontSize);
                    if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px'; }); }""", z)
                pg.wait_for_timeout(250)
            zt = '' if z == 1.0 else '-z'
            pg.screenshot(path="shots/%s-%dx%d%s-cover.png" % (TAG, W, H, zt))
            pg.click("#coverStart")
            pg.wait_for_timeout(400)
            m = pg.evaluate(MEASURE)
            print("%dx%d%s" % (W, H, zt), json.dumps(m, ensure_ascii=False))
            pg.screenshot(path="shots/%s-%dx%d%s-practice.png" % (TAG, W, H, zt))
            pg.close()
    b.close()
