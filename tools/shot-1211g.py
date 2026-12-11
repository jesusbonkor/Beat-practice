#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-11g 화면 확인용 — 로컬 서버에서 11과 3·9과 응용 2 를 세로 크기별로."""
import os, sys
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots')
TAG = os.environ.get('TAG', '1211g')
ZOOM = """(z) => { const all=[...document.querySelectorAll('*')].map(el=>[el,parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el,f])=>{ if(f) el.style.fontSize=(f*z).toFixed(2)+'px'; }); }"""
JOBS = [
    (197, 427, 1.0, [('11과3', 11, '거꾸로 점리듬'), ('9과응용2', 9, '디스 올드 맨 점리듬')]),
    (288, 560, 1.0, [('11과3', 11, '거꾸로 점리듬'), ('9과응용2', 9, '디스 올드 맨 점리듬')]),
    (360, 740, 1.45, [('11과3', 11, '거꾸로 점리듬'), ('9과응용2', 9, '디스 올드 맨 점리듬')]),
]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, Z, items in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until='load'); pg.wait_for_timeout(500)
        pg.click('#coverStart'); pg.wait_for_timeout(400)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z); pg.wait_for_timeout(250)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(800)
        for name, les, title in items:
            idx = pg.evaluate("""(a) => { const P = window.__rb.pages; let x = -1;
                P.forEach((p,k) => { if (p.lesson.no === a[0] && (a[1] === null || p.item.title === a[1])) x = k; });
                return x; }""", [les, title])
            pg.evaluate('n => window.__rb.go(n)', idx); pg.wait_for_timeout(700)
            tag = '%sx%s' % (W, H) + ('-z145' if Z != 1.0 else '')
            pg.screenshot(path=f'{OUT}/{TAG}-{tag}-{name}.png')
            print(tag, name, 'errs', errs[:1])
        ctx.close()
    b.close()
