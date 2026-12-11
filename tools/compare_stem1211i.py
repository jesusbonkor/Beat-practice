#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""전 판(h)과 이번 판(i)의 악보 칸을 같은 화면 크기로 찍어 나란히 비교한다."""
import os, subprocess
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'shots')
BEFORE = os.path.join(os.path.dirname(ROOT), '_bp_before', 'index.html')
AFTER = os.path.join(ROOT, 'index.html')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')

ZOOMJS = """(z) => {
  const all = [...document.querySelectorAll('*')].map(el => [el, parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el, f]) => { if (f) el.style.fontSize = (f * z).toFixed(2) + 'px'; });
}"""
JOBS = [(197, 427, 1.0, '197x427'), (360, 740, 1.45, '360x740-글자1.45')]
TARGETS = [(9, '디스 올드 맨 점리듬', '9과-응용2'), (11, '거꾸로 점리듬', '11과-3번')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for tag, url in (('before', BEFORE), ('after', AFTER)):
        for W, H, z, wt in JOBS:
            pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=4, locale='ko-KR')
            pg.goto('file://' + url, wait_until='networkidle')
            pg.wait_for_timeout(450)
            pg.click('#coverStart')
            pg.wait_for_timeout(300)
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
                pg.locator('#scoreWrap').screenshot(
                    path=os.path.join(OUT, '비교-%s-%s-%s.png' % (tag, wt, tt)))
            pg.close()
    b.close()

# 나란히 붙이기 — 왼쪽 h(전), 오른쪽 i(이번)
from PIL import Image, ImageDraw
for W, H, z, wt in JOBS:
    for ln, title, tt in TARGETS:
        a = Image.open(os.path.join(OUT, '비교-before-%s-%s.png' % (wt, tt)))
        c = Image.open(os.path.join(OUT, '비교-after-%s-%s.png' % (wt, tt)))
        h = min(a.height, c.height)
        a = a.crop((0, 0, a.width, h)); c = c.crop((0, 0, c.width, h))
        gap, top = 24, 56
        canvas = Image.new('RGB', (a.width + c.width + gap*3, h + top + 24), 'white')
        canvas.paste(a, (gap, top)); canvas.paste(c, (gap*2 + a.width, top))
        d = ImageDraw.Draw(canvas)
        d.text((gap, 16), 'v=20261211h (before)', fill='#333')
        d.text((gap*2 + a.width, 16), 'v=20261211i (after)', fill='#c2410c')
        d.line([(gap*2 + a.width - gap//2, 0), (gap*2 + a.width - gap//2, canvas.height)], fill='#bbb', width=2)
        canvas.save(os.path.join(OUT, '기둥줄-비교-%s-%s.png' % (wt, tt)))
        print('기둥줄-비교-%s-%s.png' % (wt, tt), canvas.size)
