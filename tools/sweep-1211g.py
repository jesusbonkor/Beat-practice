#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""181화면 전수 — 오선 한 칸(spacing)의 화면 px 을 모아 분포를 본다(전/후 비교용)."""
import os, json, statistics, sys
from playwright.sync_api import sync_playwright
BASE = 'file:///workspace/work/beat-practice-web/index.html'
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
W = int(os.environ.get('W', '360')); H = int(os.environ.get('H', '740'))
TAG = os.environ.get('TAG', 'now')
ZOOM = """(z) => { const all=[...document.querySelectorAll('*')].map(el=>[el,parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el,f])=>{ if(f) el.style.fontSize=(f*z).toFixed(2)+'px'; }); }"""
JS = r"""() => {
  const out = [];
  const P = window.__rb.pages;
  for (let n = 0; n < P.length; n++) {
    window.__rb.go(n);
    const svgs = [...document.querySelectorAll('#scoreWrap svg.sys')];
    const vals = svgs.map(svg => {
      const vb = svg.viewBox.baseVal, r = svg.getBoundingClientRect();
      const k = Math.min(r.width / vb.width, r.height / vb.height);
      const lines = [...svg.querySelectorAll('line.sf-line')].map(l => +l.getAttribute('y1')).sort((a,b)=>a-b);
      const sp = lines.length >= 5 ? (lines[4]-lines[0])/4 : +svg.dataset.s;
      return +(sp * k).toFixed(2);
    });
    out.push([P[n].lesson.no, P[n].item.title, vals.length ? +(vals.reduce((a,b)=>a+b,0)/vals.length).toFixed(2) : 0]);
  }
  return out;
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': W, 'height': H}, locale='ko-KR')
    pg = ctx.new_page(); pg.goto(BASE, wait_until='load'); pg.wait_for_timeout(400)
    pg.click('#coverStart'); pg.wait_for_timeout(300)
    if os.environ.get('Z'):
        pg.evaluate(ZOOM, float(os.environ['Z'])); pg.wait_for_timeout(250)
        pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(800)
    rows = pg.evaluate(JS)
    vals = [r[2] for r in rows if r[2] > 0]
    print(TAG, W, H, os.environ.get('Z', '1.0'), 'pages', len(rows),
          'median %.2f' % statistics.median(vals), 'min %.2f' % min(vals), 'max %.2f' % max(vals),
          'mean %.2f' % (sum(vals)/len(vals)))
    json.dump(rows, open('/tmp/sp-%s-%dx%d.json' % (TAG, W, H), 'w'))
    b.close()
