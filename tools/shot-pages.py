#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""과·곡 제목으로 화면을 찍는다 (세로/가로·글자 배율 지정)."""
import os, json, sys
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
W, H = int(os.environ.get('W', '360')), int(os.environ.get('H', '667'))
Z = float(os.environ.get('Z', '1.0'))
TITLE = os.environ.get('TITLE', '디스 올드 맨 점리듬')
TAG = os.environ.get('TAG', 'x')
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const f = parseFloat(getComputedStyle(el).fontSize); if (f) el.style.fontSize = (f*z).toFixed(1)+'px'; }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
    pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
    pg.click('#coverStart'); pg.wait_for_timeout(300)
    i = pg.evaluate("""(t) => { const P = window.__rb.pages; let x = -1;
        P.forEach((p, k) => { if (p.item.title === t && x < 0) x = k; }); return x; }""", TITLE)
    if i < 0:
        print('없는 제목:', TITLE); sys.exit(1)
    pg.evaluate('n => window.__rb.go(n)', i); pg.wait_for_timeout(300)
    if Z != 1.0:
        pg.evaluate(ZOOM, Z); pg.wait_for_timeout(300)
        pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(600)
    out = f'shots/{TAG}-{W}x{H}z{Z}.png'
    pg.screenshot(path=out)
    print(out, pg.evaluate('() => document.getElementById("scoreWrap").clientHeight'), '/', H)
    b.close()
