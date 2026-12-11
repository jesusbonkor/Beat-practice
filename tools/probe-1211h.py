#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-11h 검수 — 기둥 길이·악보 크기·아래 단추 높이를 g판과 같은 자로 잰다.

사용: python3 tools/probe-1211h.py <URL> <tag>
  197×427, 288×560, 360×740(글자 1.45배) 에서 11과 3번('거꾸로 점리듬')과
  9과 응용 2('디스 올드 맨 점리듬')를 열어 다음을 잰다.
  · spacing : 오선 한 칸(단선은 data-s)이 화면에서 몇 px 인가 — 악보 크기
  · stem    : 기둥 한 개의 화면 길이(px) 중앙값 — 기둥 길이
  · ctl     : 듣기·반복·60|72·메트로놈 네 단추 높이(px)
  · score   : 악보 칸이 화면에서 차지하는 비율(%)
"""
import os
import sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'file:///workspace/work/beat-practice-web/index.html'
TAG = sys.argv[2] if len(sys.argv) > 2 else 'h'
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots')
ZOOM = """(z) => { const all=[...document.querySelectorAll('*')].map(el=>[el,parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el,f])=>{ if(f) el.style.fontSize=(f*z).toFixed(2)+'px'; }); }"""
MEASURE = """
() => {
  const pr = document.getElementById('progress');
  const svgs = [...document.querySelectorAll('#scoreWrap svg.sys')];
  const spacing = [], stems = [];
  svgs.forEach(svg => {
    const vb = svg.viewBox.baseVal, r = svg.getBoundingClientRect();
    const k = Math.min(r.width / vb.width, r.height / vb.height);
    const ys = [...svg.querySelectorAll('line.sf-line')].map(l => +l.getAttribute('y1')).sort((a, b) => a - b);
    spacing.push(+(((ys.length >= 5 ? (ys[4] - ys[0]) / 4 : +svg.dataset.s)) * k).toFixed(1));
    [...svg.querySelectorAll('line.stem')].forEach(l => {
      const d = Math.abs(+l.getAttribute('y2') - +l.getAttribute('y1'));
      if (d > 0.5) stems.push(+(d * k).toFixed(1));
    });
  });
  stems.sort((a, b) => a - b);
  const ctl = ['playBtn', 'repBtn', 'bpmSeg', 'metroBtn'].map(id => +document.getElementById(id).getBoundingClientRect().height.toFixed(1));
  const pager = +document.querySelector('.pager').getBoundingClientRect().height.toFixed(1);
  return { title: pr.textContent.trim(), cut: pr.scrollWidth - pr.clientWidth,
           spacing: spacing, stem: stems[Math.floor(stems.length / 2)], stemN: stems.length,
           ctl: ctl, pager: pager,
           ctlCut: ['playBtn', 'repBtn', 'bpmSeg', 'metroBtn'].map(id => { const e = document.getElementById(id); return e.scrollWidth - e.clientWidth; }),
           score: +(document.getElementById('scoreWrap').clientHeight / innerHeight * 100).toFixed(1),
           scorePx: Math.round(document.getElementById('scoreWrap').getBoundingClientRect().height),
           zoom: document.getElementById('practice').style.zoom || '1',
           cls: document.getElementById('practice').className };
}
"""
JOBS = [
    (197, 427, 1.0, '197x427'),
    (288, 560, 1.0, '288x560'),
    (360, 740, 1.45, '360x740-z145'),
]
ITEMS = [('11과3', 11, '거꾸로 점리듬'), ('9과응용2', 9, '디스 올드 맨 점리듬')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, Z, tg in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(700)
        pg.click('#coverStart')
        pg.wait_for_timeout(500)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z)
            pg.wait_for_timeout(250)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))')
            pg.wait_for_timeout(900)
        for name, les, title in ITEMS:
            idx = pg.evaluate("""(a) => { const P = window.__rb.pages; let x = -1;
                P.forEach((p, k) => { if (p.lesson.no === a[0] && (a[1] === null || p.item.title === a[1])) x = k; });
                return x; }""", [les, title])
            pg.evaluate('n => window.__rb.go(n)', idx)
            pg.wait_for_timeout(800)
            m = pg.evaluate(MEASURE)
            pg.screenshot(path=f'{OUT}/{TAG}-{tg}-{name}.png')
            print(tg, name, m, 'errs', errs[:1])
        ctx.close()
    b.close()
