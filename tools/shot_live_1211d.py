#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트(jesusbonkor.github.io/Beat-practice)에서 9과 응용 2 화면을 찍는다.
   세로 360×740 글자1.45 · 좁은 280×560 글자1.45 · 보통 412×915 · 가로 760×360,
   단을 넘겼을 때(2단·3단, 3단·4단)도 함께."""
import os
from playwright.sync_api import sync_playwright

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'shots')
URL = 'https://jesusbonkor.github.io/Beat-practice/?v=20261211d'
TITLE = '디스 올드 맨 점리듬'

ZOOM = """(z) => {
  document.querySelectorAll('*').forEach(el => {
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px';
  });
}"""

JOBS = [
    (360, 740, 1.45, '세로360x740-글자1.45'),
    (360, 740, 1.0, '세로360x740'),
    (280, 560, 1.45, '좁은280x560-글자1.45'),
    (412, 915, 1.45, '세로412x915-글자1.45'),
    (760, 360, 1.0, '가로760x360'),
]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for W, H, Z, tag in JOBS:
        pg = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR').new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(500)
        pg.click('#coverStart')
        pg.wait_for_timeout(300)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z)
            pg.wait_for_timeout(200)
            pg.evaluate("() => window.dispatchEvent(new Event('resize'))")
            pg.wait_for_timeout(600)
        i = pg.evaluate("""(t) => { const P = window.__rb.pages; let k = -1;
            P.forEach((p, j) => { if (p.item.title === t) k = j; }); return k; }""", TITLE)
        pg.evaluate("n => window.__rb.go(n)", i)
        pg.wait_for_timeout(600)
        f1 = f'{OUT}/live-{tag}-9과응용2-1단2단.png'
        pg.screenshot(path=f1)
        info = pg.evaluate("""() => {
          const b = document.getElementById('scoreWrap');
          const r = b.getBoundingClientRect();
          const list = [...b.querySelectorAll('svg.sys')];
          const vis = list.map((s, j) => { const q = s.getBoundingClientRect();
            return (q.top >= r.top - 2 && q.bottom <= r.bottom + 2) ? j : -1; }).filter(j => j >= 0);
          return { box: Math.round(r.height), sys: list.length, vis: vis,
                   vb: list.length ? Math.round(list[0].viewBox.baseVal.width) : 0 };
        }""")
        print(tag, info, 'errors', errs[:2])
        # 2단으로 넘어갔을 때 / 3단으로 넘어갔을 때
        if info['sys'] >= 3:
            for ci, nm in ((1, '2단3단'), (2, '3단4단')):
                pg.evaluate("i => window.__rb.follow(window.__rb.cur().systems[i].index0)", ci)
                pg.wait_for_timeout(900)
                pg.screenshot(path=f'{OUT}/live-{tag}-9과응용2-재생-{nm}.png')
        pg.close()
    b.close()
