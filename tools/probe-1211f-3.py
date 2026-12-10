#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""글자 확대를 '한 번만' 곱해 재현 — 삼성 인터넷 글자 크게 환경 확인용."""
import os, json
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
ZOOM1 = """(z) => {
  const all = [...document.querySelectorAll('*')].map(el => [el, parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el, f]) => { if (f) el.style.fontSize = (f * z).toFixed(2) + 'px'; });
}"""
JOBS = json.loads(os.environ.get('JOBS', '[[360,640,1.45,"za-360x640-z145"],[360,740,1.45,"zb-360x740-z145"],[360,640,1.0,"zc-360x640"]]'))
Q = r"""() => {
const R = sel => { const e=document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect(); return [+r.width.toFixed(1), +r.height.toFixed(1)]; };
const pr = document.getElementById('progress');
const one = document.querySelector('#scoreWrap svg.sys'); let sp=null;
if (one) { const lns=[...one.querySelectorAll('line.sf-line')]; if(lns.length>1) sp=+Math.abs(lns[1].getBoundingClientRect().top-lns[0].getBoundingClientRect().top).toFixed(1); }
return {progress:[pr.scrollWidth, pr.clientWidth], score:R('#scoreWrap'), topbar:[...document.querySelector('.topbar').children].map(e=>[e.className.slice(0,12),+e.getBoundingClientRect().width.toFixed(1)]),
  ctl:['playBtn','repBtn','bpmSeg','metroBtn'].map(id=>{const b=document.getElementById(id).getBoundingClientRect();return [id,+b.width.toFixed(1),+b.height.toFixed(1)]}),
  staff:sp, docW:[document.scrollingElement.scrollWidth, innerWidth], cls:document.getElementById('practice').className}; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W,H,Z,tag in JOBS:
        ctx = b.new_context(viewport={'width':W,'height':H}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        if Z != 1.0:
            pg.evaluate(ZOOM1, Z); pg.wait_for_timeout(200)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(700)
        i = pg.evaluate("""()=>{const P=window.__rb.pages;let x=-1;P.forEach((p,k)=>{if(p.lesson.no===11&&p.item.title==='거꾸로 점리듬'&&x<0)x=k;});return x;}""")
        pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(700)
        print(tag, json.dumps(pg.evaluate(Q), ensure_ascii=False))
        pg.screenshot(path=f'shots/probe3-{tag}.png')
        ctx.close()
    b.close()
