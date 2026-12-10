#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""연습 화면 각 줄의 실제 높이·글자 크기 재기 (악보에 자리를 내주기 위한 슬림화 작업용)"""
import os, json
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
JOBS = json.loads(os.environ.get('JOBS', '[[360,740,1.0]]'))
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const f = parseFloat(getComputedStyle(el).fontSize); if (f) el.style.fontSize = (f*z).toFixed(1)+'px'; }); }"""
Q = r"""() => {
  const H = sel => { const e = document.querySelector(sel); if (!e) return null;
    const cs = getComputedStyle(e); if (cs.display === 'none') return 'none';
    const b = e.getBoundingClientRect(); return {h:+b.height.toFixed(1), fs: cs.fontSize, mt: cs.marginTop, mb: cs.marginBottom}; };
  return {
    practice: H('#practice'), topbar: H('.topbar'), stages: H('#stages'), card: H('#card'),
    head: H('.card-head'), chRow: H('.ch-row'), exNo: H('#exNo'), title: H('#exTitle'), guide: H('#exGuide'),
    badge: H('.stage-badge'), mascot: H('.mascot'), checks: H('#checks'), status: H('#status'),
    score: H('#scoreWrap'), lamps: H('#lamps'), tip: H('#exTip'), controls: H('.controls'),
    playRow: H('.play-row'), play: H('#playBtn'), rep: H('#repBtn'), ctrlRow: H('.ctrl-row'),
    seg: H('#bpmSeg'), toggle: H('#metroBtn'), pager: H('.pager'), pg: H('#nextBtn'),
    stageArea: H('#stageArea'), cls: document.getElementById('practice').className,
    scroll: [document.documentElement.scrollHeight, innerHeight]
  };
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for W, H, Z in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        pg.evaluate('n => window.__rb.go(n)', 40); pg.wait_for_timeout(250)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z); pg.wait_for_timeout(300)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(500)
        r = pg.evaluate(Q)
        print(f'== {W}x{H} z{Z}  {r["cls"]}  scroll={r["scroll"]}')
        for k, v in r.items():
            if k in ('cls', 'scroll'): continue
            print('   %-10s %s' % (k, v))
        ctx.close()
    b.close()
