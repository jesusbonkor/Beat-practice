#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""박자표 크기·굵기 확인용 (2026-12-11k)
   세로 360×740 · 197×427(보통 글자)에서 11과 3번 '거꾸로 점리듬' 화면을 찍고,
   박자표 숫자의 실제 글자 크기·굵기·잉크 자리를 함께 출력한다.
   사용: SHOT_TAG=v20261211k python3 tools/shot_ts1211k.py
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'shots')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
BASE = os.environ.get('BASE', 'file://' + ROOT + '/index.html')
TAG = os.environ.get('SHOT_TAG', 'v20261211k')

INFO = """() => {
  const svg = document.querySelector('#scoreWrap svg.sys');
  if (!svg) return null;
  const ts = [...svg.querySelectorAll('.sf-time')];
  const lines = [...svg.querySelectorAll('line.sf-line')].map(l => +l.getAttribute('y1')).sort((a, b) => a - b);
  const s = parseFloat(svg.dataset.s || 0);
  const cv = document.createElement('canvas').getContext('2d');
  const ink = t => {
    const fs = +t.getAttribute('font-size');
    const w = (getComputedStyle(t).fontWeight || '600').trim();
    cv.font = w + ' 100px "Pretendard","Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",system-ui,sans-serif';
    const m = cv.measureText(t.textContent);
    const a = m.actualBoundingBoxAscent / 100, d = Math.max(0, m.actualBoundingBoxDescent || 0) / 100;
    const y = +t.getAttribute('y');
    return { t: t.textContent, fs: +fs.toFixed(2), w: w, a: +(a * fs).toFixed(2), d: +(d * fs).toFixed(2),
             top: +(y - a * fs).toFixed(2), bot: +(y + d * fs).toFixed(2), inkH: +((a + d) * fs).toFixed(2) };
  };
  return {
    s: +s.toFixed(2), lines: lines.map(y => +y.toFixed(2)),
    ts: ts.map(ink),
    inkInSpaces: ts.length === 2 ? +((ink(ts[0]).inkH + ink(ts[1]).inkH) / 2 / s).toFixed(3) : null,
  };
}"""

JOBS = [(360, 740, '360x740'), (197, 427, '197x427')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, wt in JOBS:
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until='networkidle')
        pg.wait_for_timeout(500)
        pg.click('#coverStart')
        pg.wait_for_timeout(350)
        # 11과 3번째 화면 = 연습 2‑1 '거꾸로 점리듬'
        idx = pg.evaluate("""() => {
          const list = [];
          window.__rb.pages.forEach((p, k) => { if (p.lesson.no === 11) list.push(k); });
          return list[2];
        }""")
        pg.evaluate('n => window.__rb.go(n)', idx)
        pg.wait_for_timeout(450)
        full = os.path.join(OUT, '박자표-%s-%s-11과3.png' % (TAG, wt))
        pg.screenshot(path=full)
        scr = pg.locator('#scoreWrap')
        bb = scr.bounding_box()
        pg.locator('#scoreWrap').screenshot(path=os.path.join(OUT, '박자표-%s-%s-11과3-악보.png' % (TAG, wt)))
        # 박자표가 있는 왼쪽 위 모서리를 크게 — 굵기·크기를 눈으로 보려고
        dpr = 3
        pg.screenshot(path=os.path.join(OUT, '박자표-%s-%s-11과3-확대.png' % (TAG, wt)),
                      clip={'x': max(0, bb['x']), 'y': max(0, bb['y']),
                            'width': min(W, 130), 'height': min(H, 120)})
        print(wt, 'idx', idx, 'dpr', dpr, 'errors', errs[:2])
        print('  ', pg.evaluate(INFO))
        pg.close()
    b.close()
