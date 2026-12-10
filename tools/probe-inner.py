#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한 화면의 시스템 자리·크기 속살(_k·_vbW·_need2·tight 여부) 재기"""
import os, json
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
JOBS = json.loads(os.environ.get('JOBS', '[[360,740,1.45]]'))
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const f = parseFloat(getComputedStyle(el).fontSize); if (f) el.style.fontSize = (f*z).toFixed(1)+'px'; }); }"""
Q = r"""() => {
  const p = window.__rb.cur(), b = document.getElementById('scoreWrap');
  return { k: +(p._k||0).toFixed(2), vbW: p._vbW, base: p._baseW, slotH: p._slotH, hMax: p._hMax,
    need2: p._need2, boxH: b.clientHeight, boxW: b.clientWidth, cls: document.getElementById('practice').className,
    tight: [...b.querySelectorAll('svg.sys')].map(s => s.dataset.tight || ''),
    n: p.systems.length };
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for W, H, Z in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z); pg.wait_for_timeout(300)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(500)
        print(f'== {W}x{H} z{Z}')
        for ln, title in [(9, None), (1, None), (21, None), (17, None)]:
            for k in range(3):
                idx = pg.evaluate("""(a) => { const P = window.__rb.pages; const l = [];
                    P.forEach((p,i) => { if (p.lesson.no === a) l.push(i); });
                    return l[Math.min(a, l.length-1)]; }""", ln)
                pg.evaluate('n => window.__rb.go(n)', idx); pg.wait_for_timeout(250)
                r = pg.evaluate(Q)
                cur = pg.evaluate('() => window.__rb.cur().item.title + " (" + window.__rb.cur().systems.length + "단)"')
                print('  %-34s %s' % (cur, r))
                break
        ctx.close()
    b.close()
