#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-11f — 세로 좁은 화면에서 높이 배분·음표 크기 재기."""
import os, json
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
JOBS = json.loads(os.environ.get('JOBS', '[[197,427,"거꾸로 점리듬"],[197,427,"디스 올드 맨 점리듬"]]'))
Q = r"""() => {
  const R = sel => { const e = document.querySelector(sel); if (!e) return null;
    const r = e.getBoundingClientRect(); return +r.height.toFixed(1); };
  const one = document.querySelector('#scoreWrap svg.sys');
  let head=null, sp=null;
  if (one) { const vb = one.viewBox.baseVal;
    const k = Math.min(one.getBoundingClientRect().width/vb.width, one.getBoundingClientRect().height/vb.height);
    const el = one.querySelector('.beat ellipse.nh, .beat path.nhh');
    const bb = el && el.getBBox();
    head = bb ? +(bb.width*k).toFixed(1) : null;
    const lns = [...one.querySelectorAll('line.sf-line')];
    sp = lns.length>1 ? +Math.abs(lns[1].getBoundingClientRect().top - lns[0].getBoundingClientRect().top).toFixed(1) : null;
  }
  const p = window.__rb.cur();
  return {vh: innerHeight, topbar:R('.topbar'), stages:R('.stages'), head:R('.card-head'),
    checks:R('.checks'), status:R('.status'), score:R('#scoreWrap'), lamps:R('.lamps'),
    tip:R('.ex-tip'), ctrls:R('.controls'), pager:R('.pager'), card:R('#card'),
    k: p._k, vbW: p._vbW, baseW: p._baseW, headpx: head, staffpx: sp,
    pct: +(document.getElementById('scoreWrap').clientHeight/innerHeight*100).toFixed(1),
    cls: document.getElementById('practice').className, zoom: document.getElementById('practice').style.zoom};
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, title in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3, locale='ko-KR')
        pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        i = pg.evaluate("""(t) => { const P=window.__rb.pages; let x=-1;
            P.forEach((p,k)=>{ if (p.item.title===t && x<0) x=k; }); return x; }""", title)
        pg.evaluate('n => window.__rb.go(n)', i); pg.wait_for_timeout(700)
        print(W, H, title, json.dumps(pg.evaluate(Q), ensure_ascii=False))
        pg.screenshot(path=f'shots/probe2-{W}x{H}-{title[:6]}.png')
        ctx.close()
    b.close()
