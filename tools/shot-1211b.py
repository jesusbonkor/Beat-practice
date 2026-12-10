#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""수정 뒤 화면 확인 — 세로·가로, 9과 응용(환희의 송가) + 재생 자동 추적"""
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


def find(pg, lesson, title):
    return pg.evaluate("""([ln,t])=>{const P=window.__rb.pages;let i=-1;
      P.forEach((p,k)=>{if(p.lesson.no===ln&&p.item.title.indexOf(t)>=0&&i<0)i=k;});return i;}""",
                       [lesson, title])


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    for (W, H, z, name) in [(360, 740, 1.45, '세로-360x740-글자1.45'),
                            (760, 360, 1.45, '가로-760x360-글자1.45')]:
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2.2, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(400)
        pg.click('#coverStart')
        pg.wait_for_timeout(300)
        pg.evaluate('n=>window.__rb.go(n)', find(pg, 9, '환희의 송가'))
        pg.wait_for_timeout(200)
        if z != 1.0:
            pg.evaluate(ZOOM, z)
            pg.wait_for_timeout(150)
            pg.evaluate("()=>window.dispatchEvent(new Event('resize'))")
            pg.wait_for_timeout(450)
        pg.screenshot(path=f'{OUT}/{TAG}-{name}-9과응용.png')
        # 재생 후 3단째 음표로 따라가는지
        info = pg.evaluate("""()=>{
          const P=window.__rb.pages, cur=window.__rb.cur();
          const svgs=document.querySelectorAll('#scoreWrap svg.sys');
          const last=svgs[svgs.length-1];
          const c=[...last.querySelectorAll('.beat')].pop();
          const i=+c.getAttribute('data-i');
          const before=document.getElementById('scoreWrap').scrollTop;
          const after=window.__rb.follow(i);
          return {systems:svgs.length, before:Math.round(before), after:Math.round(after),
                  sysH:Math.round(last.getBoundingClientRect().height),
                  boxH:Math.round(document.getElementById('scoreWrap').getBoundingClientRect().height)};}""")
        pg.wait_for_timeout(700)
        pg.screenshot(path=f'{OUT}/{TAG}-{name}-9과응용-따라가기.png')
        print(name, info, 'errors', errs)
        pg.close()
    b.close()
