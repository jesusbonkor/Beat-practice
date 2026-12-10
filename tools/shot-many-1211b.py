#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""여러 화면·여러 과 확인용 스크린샷 (수정 뒤)"""
import os, sys
from playwright.sync_api import sync_playwright

CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'shots')
URL = sys.argv[1] if len(sys.argv) > 1 else 'file:///workspace/work/beat-practice-web/index.html'
TAG = sys.argv[2] if len(sys.argv) > 2 else '수정후'

ZOOM = """(z)=>{const l=[];document.querySelectorAll('#practice *').forEach(el=>{
  if(el.ownerSVGElement) return;
  const fs=parseFloat(getComputedStyle(el).fontSize);
  const pf=el.parentElement?parseFloat(getComputedStyle(el.parentElement).fontSize):fs;
  if(fs&&Math.abs(fs-pf)>0.05) l.push([el,fs]);});
  l.forEach(([el,fs])=>{el.style.fontSize=(fs*z).toFixed(1)+'px';});}"""

JOBS = [
    (360, 740, 1.45, '세로360', [(1, '한 박씩 고르게'), (6, '한 박과 한 박 쉬기'), (21, '환희의 송가 종합'), (9, '환희의 송가')]),
    (760, 360, 1.45, '가로760', [(1, '한 박씩 고르게'), (21, '환희의 송가 종합'), (9, '환희의 송가')]),
    (385, 162, 1.0, '가로385x162', [(9, '환희의 송가')]),
    (280, 480, 1.5, '세로280x480', [(9, '환희의 송가'), (1, '한 박씩 고르게')]),
]


def find(pg, lesson, title):
    return pg.evaluate("""([ln,t])=>{const P=window.__rb.pages;let i=-1;
      P.forEach((p,k)=>{if(p.lesson.no===ln&&p.item.title.indexOf(t)>=0&&i<0)i=k;});
      if(i<0)P.forEach((p,k)=>{if(p.lesson.no===ln&&i<0)i=k;});return i;}""", [lesson, title])


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for (W, H, z, name, jobs) in JOBS:
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(400)
        pg.click('#coverStart')
        pg.wait_for_timeout(250)
        if z != 1.0:
            pg.evaluate(ZOOM, z)
            pg.wait_for_timeout(150)
            pg.evaluate("()=>window.dispatchEvent(new Event('resize'))")
            pg.wait_for_timeout(400)
        for (ln, title) in jobs:
            pg.evaluate('n=>window.__rb.go(n)', find(pg, ln, title))
            pg.wait_for_timeout(300)
            safe = title.replace(' ', '')
            pg.screenshot(path=f'{OUT}/{TAG}-{name}-{ln}과-{safe}.png')
        print(name, 'errors', errs[:3])
        pg.close()
    b.close()
