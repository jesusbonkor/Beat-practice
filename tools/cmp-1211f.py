#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""수정 전(HEAD)/후 비교 — 같은 화면 조건에서 악보 한 칸·음표 크기."""
import os, json
from playwright.sync_api import sync_playwright
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
ZOOM1 = """(z) => { const all=[...document.querySelectorAll('*')].map(el=>[el,parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el,f])=>{ if(f) el.style.fontSize=(f*z).toFixed(2)+'px'; }); }"""
Q = r"""() => {
  const one = document.querySelector('#scoreWrap svg.sys');
  const lns=[...one.querySelectorAll('line.sf-line')];
  const sp = lns.length>1 ? Math.abs(lns[1].getBoundingClientRect().top-lns[0].getBoundingClientRect().top) : null;
  const bb = one.getBoundingClientRect();
  const head = one.querySelector('.beat ellipse.nh, .beat path.nhh');
  const vb = one.viewBox.baseVal; const k = Math.min(bb.width/vb.width, bb.height/vb.height);
  const hb = head && head.getBBox();
  return {box:+document.getElementById('scoreWrap').clientHeight.toFixed(0),
          pct:+(document.getElementById('scoreWrap').clientHeight/innerHeight*100).toFixed(1),
          space:+sp.toFixed(1), head: hb? +(hb.width*k).toFixed(1):null,
          sysH:+bb.height.toFixed(0), k:(window.__rb.cur()||{})._k};
}"""
JOBS = [(360,640,1.45,'360x640-z1.45'),(360,740,1.45,'360x740-z1.45'),(288,560,1.0,'288x560')]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for root,tag0 in [('/workspace/work/_base1211f','전'), ('/workspace/work/beat-practice-web','후')]:
        for W,H,Z,tag in JOBS:
            ctx = b.new_context(viewport={'width':W,'height':H}, device_scale_factor=2, locale='ko-KR')
            pg = ctx.new_page(); pg.goto(f'file://{root}/index.html', wait_until='networkidle'); pg.wait_for_timeout(400)
            pg.click('#coverStart'); pg.wait_for_timeout(300)
            if Z!=1.0:
                pg.evaluate(ZOOM1,Z); pg.wait_for_timeout(200)
                pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(700)
            i = pg.evaluate("""()=>{const P=window.__rb.pages;let x=-1;P.forEach((p,k)=>{if(p.lesson.no===11&&p.item.title==='거꾸로 점리듬'&&x<0)x=k;});return x;}""")
            pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(700)
            print(tag0, tag, json.dumps(pg.evaluate(Q), ensure_ascii=False))
            pg.screenshot(path=f'shots/cmp-{tag0}-{tag}.png')
            ctx.close()
    b.close()
