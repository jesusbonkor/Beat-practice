#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트(20261211b) 확인 — 9과 응용(환희의 송가) 세로·가로, 큰 글자, 재생 따라가기"""
import os, sys, json
from playwright.sync_api import sync_playwright

CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'shots')
URL = 'https://jesusbonkor.github.io/Beat-practice/?v=20261211b'

ZOOM = """(z)=>{const l=[];document.querySelectorAll('#practice *').forEach(el=>{
  if(el.ownerSVGElement) return;
  const fs=parseFloat(getComputedStyle(el).fontSize);
  const pf=el.parentElement?parseFloat(getComputedStyle(el.parentElement).fontSize):fs;
  if(fs&&Math.abs(fs-pf)>0.05) l.push([el,fs]);});
  l.forEach(([el,fs])=>{el.style.fontSize=(fs*z).toFixed(1)+'px';});}"""

MEASURE = r"""
() => {
  const R = el => el.getBoundingClientRect();
  const q = s => document.querySelector(s);
  const card = q('#card'), cr = R(card);
  const ex = q('#exNo'), exr = R(ex);
  const fs = parseFloat(getComputedStyle(ex).fontSize) || 11;
  const rng = document.createRange(); rng.selectNodeContents(ex);
  const tops = [...rng.getClientRects()].filter(r => r.width > 0.5).map(r => r.top).sort((a, b) => a - b);
  let lines = 0, prev = -9999;
  tops.forEach(y => { if (y - prev > fs * 0.55) { lines++; prev = y; } });
  const ctl = R(q('.controls')), pr = R(q('.pager'));
  const st = q('#stages'), sx = R(st);
  const cut = [...st.querySelectorAll('button')].filter(b => R(b).right > sx.right + 1 || R(b).left < sx.left - 1).map(b => b.innerText.trim());
  const sw = q('#scoreWrap'), swr = R(sw);
  const svgs = [...sw.querySelectorAll('svg.sys')].map(s => Math.round(R(s).width));
  return {ver: q('link[rel=stylesheet]').href.split('?')[1],
          sub: ex.textContent, subLines: lines, subW: Math.round(exr.width),
          cardBottom: Math.round(cr.bottom), ctrlBottom: Math.round(ctl.bottom), pagerTop: Math.round(pr.top),
          tabs: st.querySelectorAll('button').length, tabCut: cut,
          stageText: [...st.querySelectorAll('button')].map(b => b.innerText.trim()).join(''),
          scoreBox: [Math.round(swr.width), Math.round(swr.height)], svgW: svgs,
          scoreMore: !!q('.score-more'), systems: svgs.length};
}
"""


def find(pg):
    return pg.evaluate("""()=>{const P=window.__rb.pages;let i=-1;
      P.forEach((p,k)=>{if(p.lesson.no===9&&p.item.title.indexOf('환희의 송가')>=0&&i<0)i=k;});return i;}""")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    for (W, H, z, name) in [(360, 740, 1.45, '라이브-20261211b-세로-360x740-글자1.45-9과응용'),
                            (760, 360, 1.45, '라이브-20261211b-가로-760x360-글자1.45-9과응용')]:
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2.2, locale='ko-KR')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle')
        pg.wait_for_timeout(600)
        pg.click('#coverStart')
        pg.wait_for_timeout(350)
        pg.evaluate('n=>window.__rb.go(n)', find(pg))
        pg.wait_for_timeout(300)
        if z != 1.0:
            pg.evaluate(ZOOM, z)
            pg.wait_for_timeout(150)
            pg.evaluate("()=>window.dispatchEvent(new Event('resize'))")
            pg.wait_for_timeout(500)
        print(name, json.dumps(pg.evaluate(MEASURE), ensure_ascii=False))
        pg.screenshot(path=f'{OUT}/{name}.png')

        # 재생 → 단을 넘어갈 때 자동 추적
        pg.click('#bpmSeg button[data-bpm="72"]')
        pg.wait_for_timeout(150)
        pg.click('#playBtn')
        hist = []
        for t in range(15):
            pg.wait_for_timeout(1000)
            s = pg.evaluate("""()=>{const b=document.getElementById('scoreWrap');
              const on=b.querySelector('.beat.on'); const svgs=[...b.querySelectorAll('svg.sys')];
              return [Math.round(b.scrollTop), on?svgs.indexOf(on.closest('svg')):-1];}""")
            hist.append(s)
        print('  따라가기(초,scrollTop,단):', hist)
        pg.screenshot(path=f'{OUT}/{name}-재생중.png')
        print('  errors', errs)
        pg.close()
    b.close()
