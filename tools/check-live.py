#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""올라간 사이트(깃허브 페이지)를 실제로 열어 화면을 찍고, 한 화면에 들어오는지 본다."""
import os
from playwright.sync_api import sync_playwright

os.environ.setdefault('LD_LIBRARY_PATH',
                      '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
URL = "https://jesusbonkor.github.io/Beat-practice/"
JOBS = [(280, 480, 1.5, 'live280x480'), (360, 510, 1.5, 'live360x510'), (280, 560, 1.0, 'live280'), (385, 162, 1.0, 'live385')]

FIT = """() => {
  const q = s => document.querySelector(s);
  const vis = el => el && !el.hidden && getComputedStyle(el).display !== 'none';
  const out = [];
  const de = document.documentElement;
  if (de.scrollHeight > innerHeight + 1) out.push(['doc', de.scrollHeight, innerHeight]);
  const c = q('#cover');
  if (vis(c)) {
    if (c.scrollHeight > c.clientHeight + 1) out.push(['cover', c.scrollHeight, c.clientHeight]);
    [...document.querySelectorAll('#coverInst button')].forEach(b => {
      if (b.scrollWidth > b.clientWidth + 1) out.push(['cut', b.textContent]);
    });
    ['#coverStart', '#coverPicker'].forEach(id => {
      const r = q(id).getBoundingClientRect();
      if (r.bottom > innerHeight + 1) out.push([id, Math.round(r.bottom)]);
    });
  }
  const p = q('#practice');
  if (vis(p)) {
    if (p.scrollHeight > p.clientHeight + 1) out.push(['practice', p.scrollHeight, p.clientHeight]);
    ['#nextBtn', '#prevBtn', '#playBtn'].forEach(id => {
      const r = q(id).getBoundingClientRect();
      if (r.bottom > innerHeight + 1) out.push([id, Math.round(r.bottom)]);
    });
  }
  return out;
}"""

ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => {
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px'; }); }"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    for (w, h, z, tag) in JOBS:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(900)
        if z != 1.0:
            pg.evaluate(ZOOM, z)
            pg.wait_for_timeout(300)
        cover = pg.evaluate(FIT)
        pg.screenshot(path="%s/%s%s-cover.png" % (OUT, tag, '' if z == 1 else '-z'))
        pg.click("#coverStart")
        pg.wait_for_timeout(500)
        prac = pg.evaluate(FIT)
        pg.screenshot(path="%s/%s%s-practice.png" % (OUT, tag, '' if z == 1 else '-z'))
        ver = pg.evaluate("() => [...document.querySelectorAll('link[rel=stylesheet],script[src]')].map(e=>e.getAttribute('href')||e.getAttribute('src'))")
        print(tag, 'z%s' % z, 'cover', cover, 'practice', prac, 'errs', errs)
        print('   assets', ver)
        pg.close()
    b.close()
