#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트(2026-12-11l)에서 교대 재생 화면 확인 — 배지가 악보를 가리는지 실측 + 스크린샷"""
import os
from playwright.sync_api import sync_playwright

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
URL = 'https://jesusbonkor.github.io/Beat-practice/?v=20261211l'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')

ZOOM = """(z) => {
  const all = [...document.querySelectorAll('*')].map(el => [el, parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el, f]) => { if (f) el.style.fontSize = (f * z).toFixed(2) + 'px'; });
}"""
FIND = """() => {
  const P = window.__rb.pages;
  for (let i = 0; i < P.length; i++) { const p = P[i];
    if (p.lesson.no === 11 && p.item.title.indexOf('비야 비야') >= 0 && p.item.type === 'staff') return i; }
  return 0;
}"""
STATE = """() => {
  const chip = document.getElementById('cycleBadge'), sw = document.getElementById('scoreWrap');
  const rep = document.getElementById('repBtn');
  const c = chip.getBoundingClientRect(), swr = sw.getBoundingClientRect();
  const hit = [...sw.querySelectorAll('svg.sys')].some(s => {
    const r = s.getBoundingClientRect();
    const top = Math.max(r.top, swr.top), bot = Math.min(r.bottom, swr.bottom);
    if (bot <= top) return false;
    return !(c.right <= r.left + 1 || c.left >= r.right - 1 || c.bottom <= top + 1 || c.top >= bot - 1);
  });
  return { text: chip.innerText.trim(), hidden: chip.hidden, coversScore: hit,
           cyc: rep.getAttribute('data-cyc'), ring: sw.classList.contains('cyc-solo'),
           tempo: document.getElementById('tempoLbl').textContent.trim(),
           bpmOn: document.querySelector('#bpmSeg button.on').getAttribute('data-bpm') };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    for (W, H, z, tg) in [(360, 740, 1.45, '세로360x740-글자1.45'), (197, 427, 1.0, '세로197x427'),
                          (760, 360, 1.0, '가로760x360')]:
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(500)
        pg.click('#coverStart')
        pg.wait_for_timeout(300)
        if z != 1.0:
            pg.evaluate(ZOOM, z)
            pg.wait_for_timeout(200)
            pg.evaluate("() => window.dispatchEvent(new Event('resize'))")
            pg.wait_for_timeout(500)
        pg.evaluate('n => window.__rb.go(n)', pg.evaluate(FIND))
        pg.wait_for_timeout(300)
        pg.click('button[data-bpm="72"]')
        pg.wait_for_timeout(150)
        pg.click('#repBtn'); pg.click('#repBtn')
        pg.wait_for_timeout(150)
        pg.screenshot(path=f'{OUT}/live-1211l-{tg}-교대-재생전.png')
        pg.click('#playBtn')
        pg.wait_for_function("() => document.getElementById('repBtn').getAttribute('data-cyc') === 'sound'", timeout=30000)
        pg.wait_for_timeout(250)
        s1 = pg.evaluate(STATE)
        pg.screenshot(path=f'{OUT}/live-1211l-{tg}-교대-1바퀴-소리.png')
        pg.wait_for_function("() => document.getElementById('repBtn').getAttribute('data-cyc') === 'solo'", timeout=30000)
        pg.wait_for_timeout(250)
        s2 = pg.evaluate(STATE)
        pg.screenshot(path=f'{OUT}/live-1211l-{tg}-교대-2바퀴-혼자.png')
        pg.click('#playBtn')
        pg.wait_for_timeout(200)
        s3 = pg.evaluate(STATE)
        pg.screenshot(path=f'{OUT}/live-1211l-{tg}-멈춤.png')
        print(tg, '| 소리:', s1, '| 혼자:', s2, '| 멈춤:', s3, '| errors:', errs[:2])
        pg.close()
    b.close()
print('done')
