#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한 단 안에서 음표 x 자리와 마디줄 자리 재기 (음표가 마디 안에서 고르게 퍼졌는지)"""
import os, json
from playwright.sync_api import sync_playwright
BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
W, H = int(os.environ.get('W', '360')), int(os.environ.get('H', '740'))
Q = r"""() => {
  const b = document.getElementById('scoreWrap');
  const svgs = [...b.querySelectorAll('svg.sys')];
  const out = [];
  svgs.slice(0, 2).forEach(sv => {
    const vb = sv.viewBox.baseVal, r = sv.getBoundingClientRect();
    const k = Math.min(r.width / vb.width, r.height / vb.height);
    const fx = x => +(((8 + (x - 8) * 1) / vb.width) * 100).toFixed(1);   /* viewBox 비율 % */
    const beats = [...sv.querySelectorAll('.beat')].map(g => {
      const bb = g.getBBox();
      return { i: g.dataset.i, d: g.dataset.d, cx: +((bb.x + bb.width / 2) / vb.width * 100).toFixed(1) };
    });
    const bars = [...sv.querySelectorAll('.line.sf-bar, line.sf-bar')].map(l => +((+l.getAttribute('x1')) / vb.width * 100).toFixed(1));
    const lines = [...sv.querySelectorAll('line.sf-line')].map(l => [+l.getAttribute('x1'), +l.getAttribute('x2')]);
    out.push({ vbW: Math.round(vb.width), H: Math.round(vb.height), scale: +k.toFixed(2),
      beats: beats, bars: bars, staffX: lines.length ? lines[0] : null });
  });
  return out;
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page(); pg.goto(BASE, wait_until='networkidle'); pg.wait_for_timeout(400)
    pg.click('#coverStart'); pg.wait_for_timeout(300)
    idx = int(os.environ.get('IDX', '40'))
    pg.evaluate('n => window.__rb.go(n)', idx); pg.wait_for_timeout(300)
    print(pg.evaluate('() => window.__rb.cur().item.title + " / " + window.__rb.cur().systems.length + "단"'))
    print(json.dumps(pg.evaluate(Q), ensure_ascii=False, indent=1)[:2000])
    b.close()
