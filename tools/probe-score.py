#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""악보 크기·자리 재기 — 세로/가로, 글자 배율별로 악보 칸이 화면에서 차지하는 비율과
   음표·오선의 실제 화면 크기(px)를 잰다. (2026-12-11 목사님 '악보 더 크게' 작업용)"""
import os, sys, json
from playwright.sync_api import sync_playwright

BASE = os.environ.get('BASE', 'http://127.0.0.1:8765/')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')

JOBS = json.loads(os.environ.get('JOBS', '[[360,740,1.0]]'))
LESSON = int(os.environ.get('LESSON', '9'))
ITEM = int(os.environ.get('ITEM', '0'))          # 0=첫 응용곡 자리로 이동(과의 마지막 단계)

ZOOM = """(z) => {
  document.querySelectorAll('*').forEach(el => {
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px';
  });
}"""

MEASURE = r"""() => {
  const r = el => { const b = el.getBoundingClientRect(); return {x:+b.x.toFixed(1), y:+b.y.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1)}; };
  const sw = document.getElementById('scoreWrap');
  const svgs = [...document.querySelectorAll('#scoreWrap svg.sys')];
  const out = { vw: innerWidth, vh: innerHeight, score: r(sw), scorePct: +(r(sw).h / innerHeight * 100).toFixed(1),
    card: r(document.getElementById('card')), topbar: r(document.querySelector('.topbar')),
    stages: r(document.getElementById('stages')), pager: r(document.querySelector('.pager')),
    head: r(document.querySelector('.card-head')), controls: r(document.querySelector('.controls')),
    checks: r(document.getElementById('checks')), title: r(document.getElementById('exTitle')),
    titleFont: getComputedStyle(document.getElementById('exTitle')).fontSize,
    progW: (() => { const p = document.getElementById('progress'); return [p.scrollWidth, p.clientWidth, p.textContent]; })(),
    tight: document.getElementById('practice').className,
    systems: svgs.map(s => {
      const vb = s.viewBox.baseVal, rr = s.getBoundingClientRect();
      const k = Math.min(rr.width / vb.width, rr.height / vb.height);
      let head = null, line = null;
      const b = s.querySelector('.beat');
      if (b) {
        const hEl = b.querySelector('path, ellipse');
        if (hEl) { const bb = hEl.getBBox(); head = { w: +(bb.width * k).toFixed(1), h: +(bb.height * k).toFixed(1) }; }
      }
      const lns = [...s.querySelectorAll('line.sf-line')];
      if (lns.length > 1) line = +(Math.abs(lns[1].getBoundingClientRect().top - lns[0].getBoundingClientRect().top)).toFixed(1);
      return { vbW: Math.round(vb.width), H: Math.round(vb.height), rect: r(s),
        scale: +k.toFixed(2), head, space: line,
        drawnW: +(vb.width * k).toFixed(1), fillW: +(vb.width * k / rr.width * 100).toFixed(1),
        fillH: +(vb.height * k / rr.height * 100).toFixed(1) };
    }) };
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    for W, H, Z in JOBS:
        ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE, wait_until='networkidle')
        pg.wait_for_timeout(400)
        pg.click('#coverStart')
        pg.wait_for_timeout(300)
        if Z != 1.0:
            pg.evaluate(ZOOM, Z)
            pg.wait_for_timeout(400)
            pg.evaluate('() => { window.dispatchEvent(new Event("resize")); }')
            pg.wait_for_timeout(500)
        # 9과 응용(마지막 단계) 두 번째 곡
        idx = pg.evaluate("""(a) => { const P = window.__rb.pages; const l = [];
            P.forEach((p,i) => { if (p.lesson.no === a[0] && p.item.kind === 'song') l.push(i); });
            return l.length ? l[Math.min(a[1], l.length-1)] : -1; }""", [LESSON, ITEM])
        if idx >= 0:
            pg.evaluate('n => window.__rb.go(n)', idx)
            pg.wait_for_timeout(400)
        m = pg.evaluate(MEASURE)
        print(f'=== {W}x{H} 글자{Z}  ({m["tight"]})')
        print(f'  화면 {m["vw"]}x{m["vh"]} | 악보칸 {m["score"]["h"]}px = {m["scorePct"]}%  카드 {m["card"]["h"]}')
        print(f'  상단바 {m["topbar"]["h"]} 탭 {m["stages"]["h"]} 카드머리 {m["head"]["h"]} '
              f'체크 {m["checks"]["h"]} 조작 {m["controls"]["h"]} 하단 {m["pager"]["h"]}')
        print(f'  제목 {m["titleFont"]} (높이 {m["title"]["h"]})  진행표시 폭 {m["progW"][0]}/{m["progW"][1]} "{m["progW"][2]}"')
        for s in m['systems'][:6]:
            print(f'   단 vb={s["vbW"]}x{s["H"]} 배율{s["scale"]} 칸높이{s["rect"]["h"]} '
                  f'음표머리{s["head"]} 오선칸{s["space"]} 가로채움{s["fillW"]}% 세로채움{s["fillH"]}%')
        if errs: print('  errors:', errs[:3])
        tg = f'{W}x{H}z{Z}'
        pg.screenshot(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shots', f'probe-{tg}.png'))
        ctx.close()
    b.close()
