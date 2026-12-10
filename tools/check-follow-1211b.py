#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""재생 중 자동 단 추적 확인 — 듣기를 눌러 실제 연주가 단을 넘어갈 때 악보 칸이 따라오는지"""
import os, sys
from playwright.sync_api import sync_playwright

CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
URL = sys.argv[1] if len(sys.argv) > 1 else 'file:///workspace/work/beat-practice-web/index.html'

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    for (W, H) in [(360, 740), (760, 360)]:
        pg = b.new_page(viewport={'width': W, 'height': H})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(400)
        pg.click('#coverStart')
        pg.wait_for_timeout(300)
        i = pg.evaluate("""()=>{const P=window.__rb.pages;let i=-1;
          P.forEach((p,k)=>{if(p.lesson.no===9&&p.item.title.indexOf('환희의 송가')>=0&&i<0)i=k;});return i;}""")
        pg.evaluate('n=>window.__rb.go(n)', i)
        pg.wait_for_timeout(250)
        pg.click('#bpmSeg button[data-bpm="72"]')
        pg.wait_for_timeout(120)
        pg.click('#playBtn')
        shown = []
        for t in range(14):
            pg.wait_for_timeout(1000)
            s = pg.evaluate("""()=>{const b=document.getElementById('scoreWrap');
              const on=b.querySelector('.beat.on');
              const svgs=[...b.querySelectorAll('svg.sys')];
              return {t:Math.round(b.scrollTop), sys: on?svgs.indexOf(on.closest('svg')):-1};}""")
            shown.append((t + 1, s['t'], s['sys']))
        print('%dx%d' % (W, H), shown, 'errors', errs)
        pg.close()
    b.close()
