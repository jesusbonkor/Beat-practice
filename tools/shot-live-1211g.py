#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트(2026-12-11g) 확인용 — 11과 3번·9과 응용 2를 세로 여러 크기로."""
import os
from playwright.sync_api import sync_playwright
URL = 'https://jesusbonkor.github.io/Beat-practice/?v=20261211g'
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots')
ZOOM = """(z) => { const all=[...document.querySelectorAll('*')].map(el=>[el,parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el,f])=>{ if(f) el.style.fontSize=(f*z).toFixed(2)+'px'; }); }"""
JOBS = [
    (197, 427, 1.0, '197x427', [('11과3', 11, '거꾸로 점리듬'), ('9과응용2', 9, '디스 올드 맨 점리듬')]),
    (288, 560, 1.0, '288x560', [('11과3', 11, '거꾸로 점리듬'), ('9과응용2', 9, '디스 올드 맨 점리듬')]),
    (360, 740, 1.45, '360x740-z145', [('11과3', 11, '거꾸로 점리듬'), ('9과응용2', 9, '디스 올드 맨 점리듬')]),
]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, Z, tag, items in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(700)
        pg.click('#coverStart'); pg.wait_for_timeout(500)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z); pg.wait_for_timeout(250)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(900)
        for name, les, title in items:
            idx = pg.evaluate("""(a) => { const P = window.__rb.pages; let x = -1;
                P.forEach((p,k) => { if (p.lesson.no === a[0] && (a[1] === null || p.item.title === a[1])) x = k; });
                return x; }""", [les, title])
            pg.evaluate('n => window.__rb.go(n)', idx); pg.wait_for_timeout(800)
            pg.screenshot(path=f'{OUT}/live-1211g-{tag}-{name}.png')
            m = pg.evaluate("""() => { const pr = document.getElementById('progress');
              const svgs = [...document.querySelectorAll('#scoreWrap svg.sys')];
              const sp = svgs.map(svg => { const vb = svg.viewBox.baseVal, r = svg.getBoundingClientRect();
                const k = Math.min(r.width/vb.width, r.height/vb.height);
                const ys = [...svg.querySelectorAll('line.sf-line')].map(l=>+l.getAttribute('y1')).sort((a,b)=>a-b);
                return +(((ys.length>=5 ? (ys[4]-ys[0])/4 : +svg.dataset.s))*k).toFixed(1); });
              const ctl = ['playBtn','repBtn','bpmSeg','metroBtn'].map(id=>+document.getElementById(id).getBoundingClientRect().height.toFixed(1));
              return {title: pr.textContent.trim(), cut: pr.scrollWidth-pr.clientWidth,
                      spacing: sp, ctl: ctl,
                      fw: getComputedStyle(document.getElementById('exTitle')).fontWeight,
                      fs: getComputedStyle(document.getElementById('exTitle')).fontSize,
                      headH: +document.querySelector('.card-head').getBoundingClientRect().height.toFixed(1),
                      score: +(document.getElementById('scoreWrap').clientHeight/innerHeight*100).toFixed(1),
                      cls: document.getElementById('practice').className}; }""")
            print(tag, name, m, 'errs', errs[:1])
        ctx.close()
    b.close()
