#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""반복·교대 차례 표시 스크린샷 (2026-12-11l)

교대 재생 중 '🎵 소리 + 박자' 와 '🥁 혼자 불기' 두 순간을 실기기 비율로 찍는다.
세로 360×740(글자 1.45배) · 197×427 · 가로 760×360.
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots')
TAG = os.environ.get('TAG', '1211l')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')

ZOOM = """(z) => {
  const all = [...document.querySelectorAll('*')].map(el => [el, parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el, f]) => { if (f) el.style.fontSize = (f * z).toFixed(2) + 'px'; });
}"""
FIND = """() => {
  const P = window.__rb.pages;
  for (let i = 0; i < P.length; i++) {
    const p = P[i];
    if (p.lesson.no === 11 && p.item.title.indexOf('비야 비야') >= 0 && p.item.type === 'staff') return i;
  }
  return 0;
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    for (W, H, z, tg) in [(360, 740, 1.45, '세로360x740-글자1.45'), (197, 427, 1.0, '세로197x427'),
                          (760, 360, 1.0, '가로760x360')]:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until='load')
        page.wait_for_timeout(400)
        page.click('#coverStart')
        page.wait_for_timeout(300)
        if z != 1.0:
            page.evaluate(ZOOM, z)
            page.wait_for_timeout(200)
            page.evaluate("() => window.dispatchEvent(new Event('resize'))")
            page.wait_for_timeout(500)
        page.evaluate('n => window.__rb.go(n)', page.evaluate(FIND))
        page.wait_for_timeout(300)
        page.click('button[data-bpm="72"]')
        page.wait_for_timeout(150)
        page.click('#repBtn')       # 끔 → 같이
        page.click('#repBtn')       # 같이 → 교대
        page.wait_for_timeout(150)
        page.screenshot(path=f'{OUT}/{TAG}-{tg}-교대-재생전.png')
        page.click('#playBtn')
        # 4박 예비 뒤 첫 바퀴는 소리, 다음 바퀴는 혼자 — 실제 재생에서 그 차례를 기다린다
        page.wait_for_function("() => document.getElementById('repBtn').getAttribute('data-cyc') === 'sound'", timeout=30000)
        page.wait_for_timeout(250)
        page.screenshot(path=f'{OUT}/{TAG}-{tg}-교대-1바퀴-소리.png')
        page.wait_for_function("() => document.getElementById('repBtn').getAttribute('data-cyc') === 'solo'", timeout=30000)
        page.wait_for_timeout(250)
        page.screenshot(path=f'{OUT}/{TAG}-{tg}-교대-2바퀴-혼자.png')
        st = page.evaluate("""() => {
            const c = document.getElementById('cycleBadge'), sw = document.getElementById('scoreWrap');
            const cr = c.getBoundingClientRect(), b = document.getElementById('repBtn').getBoundingClientRect();
            const hit = [...sw.querySelectorAll('svg.sys')].some(s => {
              const r = s.getBoundingClientRect(), pr = sw.getBoundingClientRect();
              const top = Math.max(r.top, pr.top), bot = Math.min(r.bottom, pr.bottom);
              if (bot <= top) return false;
              return !(cr.right <= r.left + 1 || cr.left >= r.right - 1 || cr.bottom <= top + 1 || cr.top >= bot - 1);
            });
            return {text: c.innerText.trim(), hidden: c.hidden, hit: hit,
                    inBtn: cr.left >= b.left - 1 && cr.right <= b.right + 1,
                    cyc: document.getElementById('repBtn').getAttribute('data-cyc'),
                    ring: sw.classList.contains('cyc-solo')};
        }""")
        print(tg, st, 'errors:', errs)
        page.click('#playBtn')
        page.wait_for_timeout(150)
        page.screenshot(path=f'{OUT}/{TAG}-{tg}-멈춤-되돌아옴.png')
        ctx.close()
    b.close()
print('done')
