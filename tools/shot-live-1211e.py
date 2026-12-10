#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트(2026-12-11e) 확인용 — 9과 응용 2 「디스 올드 맨 점리듬」을
   세로(360×740·글자 1.45배)·가로(760×360)·실기기 크기(360×667)로 찍는다."""
import os
from playwright.sync_api import sync_playwright

URL = 'https://jesusbonkor.github.io/Beat-practice/?v=20261211e'
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots')
TITLE = '디스 올드 맨 점리듬'
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => {
  const f = parseFloat(getComputedStyle(el).fontSize); if (f) el.style.fontSize = (f * z).toFixed(1) + 'px'; }); }"""
JOBS = [(360, 740, 1.45, '세로360x740-글자1.45'), (360, 667, 1.0, '세로360x667'),
        (760, 360, 1.0, '가로760x360')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, Z, tag in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(600)
        pg.click('#coverStart')
        pg.wait_for_timeout(400)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z)
            pg.wait_for_timeout(300)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))')
            pg.wait_for_timeout(700)
        i = pg.evaluate("""(t) => { const P = window.__rb.pages; let x = -1;
            P.forEach((p, k) => { if (p.item.title === t && x < 0) x = k; }); return x; }""", TITLE)
        pg.evaluate('n => window.__rb.go(n)', i)
        pg.wait_for_timeout(500)
        pre = f'{OUT}/1211e-{tag}-9과응용2'
        pg.screenshot(path=pre + '-1단2단.png')
        m = pg.evaluate("""() => { const b = document.getElementById('scoreWrap');
            const svgs = [...b.querySelectorAll('svg.sys')];
            const one = svgs[0], vb = one.viewBox.baseVal;
            const k = Math.min(one.getBoundingClientRect().width / vb.width, one.getBoundingClientRect().height / vb.height);
            const el = one.querySelector('.beat ellipse.nh, .beat path.nhh');
            const bb = el && el.getBBox();
            const lns = [...one.querySelectorAll('line.sf-line')];
            return { box: b.clientHeight, pct: +(b.clientHeight / innerHeight * 100).toFixed(1), n: svgs.length,
              vbW: Math.round(vb.width), H: Math.round(vb.height), scale: +k.toFixed(2),
              head: bb ? +(bb.width * k).toFixed(1) : null,
              space: lns.length > 1 ? +Math.abs(lns[1].getBoundingClientRect().top - lns[0].getBoundingClientRect().top).toFixed(1) : null,
              cls: document.getElementById('practice').className }; }""")
        # 재생이 2단·3단으로 넘어갈 때
        for ci, name in [(1, '재생-2단3단'), (2, '재생-3단4단')]:
            pg.evaluate("i => window.__rb.follow(window.__rb.cur().systems[i].index0)", ci)
            pg.wait_for_timeout(900)
            pg.screenshot(path=f'{pre}-{name}.png')
        print(tag, m, 'errors', errs[:2])
        ctx.close()
    b.close()
