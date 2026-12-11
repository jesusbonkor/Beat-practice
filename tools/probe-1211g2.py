#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""양식 점검(2026-12-11g) — 오선 간격·음표 머리·빈 여백·단추 높이를 화면에서 잰다."""
import os, json, sys
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
ZOOM = """(z) => { const all=[...document.querySelectorAll('*')].map(el=>[el,parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el,f])=>{ if(f) el.style.fontSize=(f*z).toFixed(2)+'px'; }); }"""
JOBS = [(197, 427, 1.0), (288, 560, 1.0), (360, 740, 1.45), (360, 740, 1.0), (412, 915, 1.45)]
PAGES = [(11, '거꾸로 점리듬'), (9, '디스 올드 맨 점리듬'), (1, None), (21, None)]
MEASURE = r"""() => {
  const box = document.getElementById('scoreWrap'), br = box.getBoundingClientRect();
  const out = [];
  document.querySelectorAll('#scoreWrap svg.sys').forEach(svg => {
    const r = svg.getBoundingClientRect(); const vb = svg.viewBox.baseVal;
    const k = Math.min(r.width / vb.width, r.height / vb.height);
    const lines = [...svg.querySelectorAll('line.sf-line')].map(l => +l.getAttribute('y1'));
    const ys = lines.map(y => y).sort((a,b)=>a-b);
    let spacing = null;
    if (ys.length >= 5) spacing = (ys[4]-ys[0])/4; else if (ys.length === 1) spacing = +svg.dataset.s;
    // 실제 잉크 범위 (위·아래)
    let top = 1e9, bot = -1e9;
    svg.querySelectorAll('g.beat *, .bnum, .lyr, text, line, path, ellipse, circle, rect').forEach(e => {
      if ((e.getAttribute('class')||'') === 'band') return;
      const q = e.getBoundingClientRect();
      if (!q.height) return;
      top = Math.min(top, q.top); bot = Math.max(bot, q.bottom);
    });
    out.push({ s: +svg.dataset.s, vbW: Math.round(vb.width), H: Math.round(vb.height),
      k: +k.toFixed(3), spacingPx: spacing ? +(spacing*k).toFixed(1) : null,
      inkH: +((bot-top)).toFixed(1), slotH: +r.height.toFixed(1),
      fill: +((bot-top)/r.height).toFixed(2), head: null });
  });
  // 첫 음표 머리 너비
  const h0 = document.querySelector('#scoreWrap g.beat ellipse.nh, #scoreWrap g.beat path.nhh');
  let headW = null, headH = null;
  if (h0) { const svg = h0.closest('svg'); const vb = svg.viewBox.baseVal, r = svg.getBoundingClientRect();
    const k = Math.min(r.width/vb.width, r.height/vb.height); const b = h0.getBoundingClientRect();
    headW = +(b.width/k).toFixed(2); headH = +(b.height/k).toFixed(2); }
  const ctl = ['playBtn','repBtn','bpmSeg','metroBtn'].map(id => { const e=document.getElementById(id); const r=e.getBoundingClientRect(); return +(r.height).toFixed(1); });
  const t = document.getElementById('exTitle'), fs = parseFloat(getComputedStyle(t).fontSize);
  const fw = getComputedStyle(t).fontWeight;
  const head = document.querySelector('.card-head').getBoundingClientRect();
  const card = document.querySelector('.card').getBoundingClientRect();
  return { box: {w:+br.width.toFixed(1), h:+br.height.toFixed(1)}, sys: out, headUnit: headW,
           ctlH: ctl, title: {fs: fs, fw: fw, h: +t.getBoundingClientRect().height.toFixed(1)},
           headH: +head.height.toFixed(1), cardH: +card.height.toFixed(1),
           scorePct: +(br.height/innerHeight*100).toFixed(1), cls: document.getElementById('practice').className,
           headInk: headW };
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W, H, Z in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until='load'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z); pg.wait_for_timeout(200)
            pg.evaluate('() => window.dispatchEvent(new Event("resize"))'); pg.wait_for_timeout(800)
        for les, title in PAGES:
            idx = pg.evaluate("""(a) => { const P = window.__rb.pages; let x = -1;
                P.forEach((p,k) => { if (p.lesson.no === a[0] && (a[1] === null || p.item.title === a[1]) && x < 0) x = k; });
                return x; }""", [les, title])
            pg.evaluate('n => window.__rb.go(n)', idx); pg.wait_for_timeout(600)
            m = pg.evaluate(MEASURE)
            sp = [s['spacingPx'] for s in m['sys']]
            fills = [s['fill'] for s in m['sys']]
            print('%dx%d z%.2f L%d %s | box %s sp nsys=%d spacing=%s fill=%s head=%s ctl=%s title=%s headH=%.1f score=%s%%' %
                  (W, H, Z, les, title, m['box'], len(sp), sp[:4], fills[:2], m['headUnit'], m['ctlH'],
                   m['title'], m['headH'], m['scorePct']), m['cls'], 'errs', errs[:1])
        ctx.close()
    b.close()
