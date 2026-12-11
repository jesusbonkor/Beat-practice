#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""기둥·오선줄 진하기 확인용 (2026-12-11i)
   세로 197×427(보통 글자) · 360×740(글자 1.45배)에서
   11과 '거꾸로 점리듬' · 9과 응용2 '디스 올드 맨 점리듬' 화면을 찍는다.
   사용: SHOT_TAG=before python3 tools/shot_stem1211i.py
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'shots')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
BASE = os.environ.get('BASE', 'file://' + ROOT + '/index.html')
TAG = os.environ.get('SHOT_TAG', 'before')

ZOOMJS = """(z) => {
  const all = [...document.querySelectorAll('*')].map(el => [el, parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el, f]) => { if (f) el.style.fontSize = (f * z).toFixed(2) + 'px'; });
}"""
INFO = """() => {
  const s = document.querySelector('#scoreWrap svg.sys');
  const stem = document.querySelector('#scoreWrap line.stem');
  const line = document.querySelector('#scoreWrap line.sf-line');
  const cs = el => el ? getComputedStyle(el) : null;
  const sw = document.getElementById('scoreWrap').getBoundingClientRect();
  return {
    score: [Math.round(sw.width), Math.round(sw.height)],
    svgS: s ? s.getAttribute('data-s') : null,
    stemW: stem ? cs(stem).strokeWidth : null, stemColor: stem ? cs(stem).stroke : null,
    lineW: line ? cs(line).strokeWidth : null, lineColor: line ? cs(line).stroke : null,
    ver: (document.querySelector('link[rel=stylesheet]') || {}).href || ''
  };
}"""

JOBS = [
    (197, 427, 1.0, '197x427'),
    (360, 740, 1.45, '360x740-글자1.45'),
]
TARGETS = [
    (9, '디스 올드 맨 점리듬', '9과-응용2'),
    (11, '거꾸로 점리듬', '11과-3번'),
]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, z, wt in JOBS:
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until='networkidle')
        pg.wait_for_timeout(500)
        pg.click('#coverStart')
        pg.wait_for_timeout(350)
        if z != 1.0:
            pg.evaluate(ZOOMJS, z)
            pg.wait_for_timeout(200)
            pg.evaluate("() => window.dispatchEvent(new Event('resize'))")
            pg.wait_for_timeout(450)
        for ln, title, tt in TARGETS:
            idx = pg.evaluate("""([ln, t]) => {
              let i = -1;
              window.__rb.pages.forEach((p, k) => { if (p.lesson.no === ln && p.item.title.indexOf(t) >= 0) i = k; });
              return i;
            }""", [ln, title])
            pg.evaluate('n => window.__rb.go(n)', idx)
            pg.wait_for_timeout(400)
            path = os.path.join(OUT, '기둥줄-%s-%s-%s.png' % (TAG, wt, tt))
            pg.screenshot(path=path)
            print(wt, tt, idx, pg.evaluate(INFO))
        if errs:
            print('errors', errs[:3])
        pg.close()
    b.close()
