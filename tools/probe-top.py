#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""상단 줄 폭 재기 — 과·번호 표시가 잘리지 않을 만큼 자리가 있는지."""
import os, json
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
JOBS = json.loads(os.environ.get('JOBS', '[[320,640,1.0],[360,740,1.45],[360,740,1.6]]'))
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const f = parseFloat(getComputedStyle(el).fontSize); if (f) el.style.fontSize = (f*z).toFixed(1)+'px'; }); }"""
Q = r"""() => [...document.querySelector('.topbar').children].map(e => {
  const b = e.getBoundingClientRect();
  return {cls: e.className, txt: (e.textContent||'').trim().slice(0,22), w: +b.width.toFixed(1),
          sw: e.scrollWidth, cw: e.clientWidth, font: getComputedStyle(e).fontSize};
})"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for W, H, Z in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z); pg.wait_for_timeout(300)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(400)
        print(f'== {W}x{H} z{Z}')
        for r in pg.evaluate(Q):
            print('   %-28s %-22s w=%5.1f  text %d/%d  %s' % (r['cls'][:28], r['txt'], r['w'], r['sw'], r['cw'], r['font']))
        ctx.close()
    b.close()
