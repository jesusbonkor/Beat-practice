#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""9과 응용 연주곡(디스 올드 맨 점리듬)의 화면 index·악보 칸 높이·단 수를 재 본다."""
import os, sys, json
from playwright.sync_api import sync_playwright

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')

BASE = os.environ.get('BASE', 'http://127.0.0.1:8765/')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
W = int(os.environ.get('W', '360'))
H = int(os.environ.get('H', '740'))
Z = float(os.environ.get('Z', '1.45'))
TITLE = os.environ.get('TITLE', '디스 올드 맨 점리듬')
OUT = os.environ.get('OUT', '')

ZOOM = """(z) => {
  document.querySelectorAll('*').forEach(el => {
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px';
  });
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
    page = ctx.new_page()
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(350)
    page.click('#coverStart')
    page.wait_for_timeout(250)
    if Z != 1.0:
        page.evaluate(ZOOM, Z)
        page.wait_for_timeout(150)
        page.evaluate("() => window.dispatchEvent(new Event('resize'))")
        page.wait_for_timeout(450)
    i = page.evaluate("""(t) => { const P = window.__rb.pages; let k = -1;
        P.forEach((p, j) => { if (p.item.title === t) k = j; }); return k; }""", TITLE)
    page.evaluate("n => window.__rb.go(n)", i)
    page.wait_for_timeout(400)
    info = page.evaluate("""() => {
      const b = document.getElementById('scoreWrap');
      const svgs = [...b.querySelectorAll('svg.sys')];
      const br = b.getBoundingClientRect();
      const cls = document.getElementById('practice').className;
      return {
        cls: cls, zoom: getComputedStyle(document.getElementById('practice')).zoom,
        boxH: Math.round(br.height), boxW: Math.round(br.width),
        innerH: b.clientHeight, innerW: b.clientWidth, scrollH: b.scrollHeight,
        sys: svgs.map(s => { const r = s.getBoundingClientRect(); const vb = s.viewBox.baseVal;
                           return [Math.round(r.width), Math.round(r.height), Math.round(vb.width), Math.round(vb.height)]; }),
        dbg: [window.__rb.cur()._vbW, window.__rb.cur()._baseW, window.__rb.cur()._slotH, window.__rb.cur()._hMax, window.__rb.cur()._per],
        cardH: Math.round(document.getElementById('card').getBoundingClientRect().height),
        headH: Math.round(document.querySelector('.card-head').getBoundingClientRect().height),
        ctrlH: Math.round(document.querySelector('.controls').getBoundingClientRect().height),
        pagerH: Math.round(document.querySelector('.pager').getBoundingClientRect().height),
        stagesH: Math.round(document.getElementById('stages').getBoundingClientRect().height),
        topH: Math.round(document.querySelector('.topbar').getBoundingClientRect().height),
        title: document.getElementById('exTitle').textContent,
        no: document.getElementById('exNo').textContent
      };
    }""")
    print(json.dumps(info, ensure_ascii=False, indent=1))
    if OUT:
        page.screenshot(path=OUT)
    b.close()
