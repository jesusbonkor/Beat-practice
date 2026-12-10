#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-11f — 목사님 실기기 사진(11과 3번)을 재현할 화면 조건 찾기."""
import os, json
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots')
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => {
  const f = parseFloat(getComputedStyle(el).fontSize); if (f) el.style.fontSize = (f*z).toFixed(1)+'px'; }); }"""
JOBS = json.loads(os.environ.get('JOBS', '[[360,563,1.45,"a-360x563-z145"],[360,740,1.45,"b-360x740-z145"],[248,563,1.0,"c-248x563"],[300,563,1.2,"d-300x563"]]'))
TOP = r"""() => [...document.querySelector('.topbar').children].map(e => {
  const b = e.getBoundingClientRect();
  return {cls: e.className, txt: (e.textContent||'').trim().slice(0,22), w:+b.width.toFixed(1), h:+b.height.toFixed(1),
          sw: e.scrollWidth, cw: e.clientWidth, font: getComputedStyle(e).fontSize}; })"""
CTLS = r"""() => ['playBtn','repBtn','bpmSeg','metroBtn'].map(id => {
  const e=document.getElementById(id); const b=e.getBoundingClientRect();
  return {id, w:+b.width.toFixed(1), h:+b.height.toFixed(1), font:getComputedStyle(e).fontSize,
          dir:getComputedStyle(e).flexDirection, sw:e.scrollWidth, cw:e.clientWidth}; })"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, Z, tag in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z); pg.wait_for_timeout(300)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(700)
        i = pg.evaluate("""() => { const P = window.__rb.pages; let x=-1;
            P.forEach((p,k)=>{ if (p.lesson.no===11 && p.item.title==='거꾸로 점리듬' && x<0) x=k; }); return x; }""")
        pg.evaluate('n => window.__rb.go(n)', i); pg.wait_for_timeout(600)
        print('==', tag, 'cls', pg.evaluate("() => document.getElementById('practice').className"),
              'zoom', pg.evaluate("() => document.getElementById('practice').style.zoom"))
        for r in pg.evaluate(TOP): print('   top %-24s %-16s w=%5.1f h=%5.1f text %d/%d %s' % (r['cls'][:24], r['txt'], r['w'], r['h'], r['sw'], r['cw'], r['font']))
        for r in pg.evaluate(CTLS): print('   ctl %-8s w=%5.1f h=%5.1f font=%s dir=%s text %d/%d' % (r['id'], r['w'], r['h'], r['font'], r['dir'], r['sw'], r['cw']))
        m = pg.evaluate("""() => { const b=document.getElementById('scoreWrap'), h=document.getElementById('exTitle');
          return {box:+b.clientHeight.toFixed(1), pct:+(b.clientHeight/innerHeight*100).toFixed(1), title:h.getBoundingClientRect().height,
                  titleFont:getComputedStyle(h).fontSize}; }""")
        print('   score', m)
        pg.screenshot(path=f'{OUT}/probe-{tag}.png')
        ctx.close()
    b.close()
