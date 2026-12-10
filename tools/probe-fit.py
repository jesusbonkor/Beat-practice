#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""표지·연습 화면이 한 화면에 들어가는지 측정 (넘침 진단용).

쓰기: python3 tools/probe-fit.py 280x480:1.5 360x510:1.35 390x490:1.8
     (크기만 쓰면 배율 1.0, 생략하면 기본 목록)
"""
import os, sys, json
from playwright.sync_api import sync_playwright

os.environ.setdefault('LD_LIBRARY_PATH',
                      '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots")
SRC = "file:///workspace/work/beat-practice-web/index.html"

args = sys.argv[1:] or ['280x480:1.0', '280x480:1.5', '360x510:1.0', '360x510:1.35', '390x490:1.8', '360x640:1.0']
JOBS = []
for a in args:
    wh, _, z = a.partition(':')
    W, H = wh.split('x')
    JOBS.append((int(W), int(H), float(z or 1.0)))

ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => {
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs) el.style.fontSize = (fs * z).toFixed(1) + 'px'; }); }"""

PROBE = """() => {
  const q = s => document.querySelector(s);
  const cover = q('#cover'), pr = q('#practice');
  const vis = el => el && !el.hidden && getComputedStyle(el).display !== 'none';
  const r = el => el.getBoundingClientRect();
  const out = { docSH: document.documentElement.scrollHeight, innerH: innerHeight };
  if (vis(cover)) {
    out.cover = { sh: cover.scrollHeight, ch: cover.clientHeight, over: cover.scrollHeight - cover.clientHeight };
    const body = q('.cover-body');
    const br = r(body), art = r(q('.cover-art'));
    out.cover.bodyTop = Math.round(br.top); out.cover.bodyBottom = Math.round(br.bottom);
    out.cover.artH = Math.round(art.height);
    const st = q('#coverStart');
    out.cover.startBottom = Math.round(r(st).bottom);
    out.cover.pickBottom = Math.round(r(q('#coverPicker')).bottom);
    const inst = [...document.querySelectorAll('#coverInst button')];
    out.cover.instCut = inst.filter(b => b.scrollWidth > b.clientWidth + 1).map(b => b.textContent);
    out.cover.instRows = new Set(inst.map(b => Math.round(r(b).top))).size;
    out.cover.cls = cover.className + ' zoom=' + (cover.style.zoom || '-');
  }
  if (vis(pr)) {
    out.practice = { sh: pr.scrollHeight, ch: pr.clientHeight, over: pr.scrollHeight - pr.clientHeight };
    out.practice.lastBottom = Math.round(r(pr.lastElementChild).bottom);
    const card = q('#card');
    out.practice.cardOver = card.scrollHeight - card.clientHeight;
    out.practice.scoreH = Math.round(r(q('#scoreWrap')).height);
    out.practice.cls = pr.className + ' zoom=' + (pr.style.zoom || '-');
    out.practice.kids = [...card.children].map(c => (c.className || c.tagName) + ':' + Math.round(r(c).height));
    out.practice.svgH = [...document.querySelectorAll('#scoreWrap svg.sys')].map(s => Math.round(r(s).height));
  }
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    for (W, H, z) in JOBS:
        ctx = b.new_context(viewport={"width": W, "height": H}, locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(SRC)
        pg.wait_for_timeout(350)
        if z != 1.0:
            pg.evaluate(ZOOM, z)
            pg.wait_for_timeout(300)
        tag = '%dx%d@%s' % (W, H, z)
        a = pg.evaluate(PROBE)
        print(tag, 'COVER', json.dumps(a.get('cover'), ensure_ascii=False), 'docSH', a['docSH'])
        pg.screenshot(path="%s/probe-%s-cover.png" % (OUT, tag))
        pg.click('#coverStart')
        pg.wait_for_timeout(350)
        a = pg.evaluate(PROBE)
        print(tag, 'PRACT', json.dumps(a.get('practice'), ensure_ascii=False), 'docSH', a['docSH'])
        pg.screenshot(path="%s/probe-%s-practice.png" % (OUT, tag))
        ctx.close()
    b.close()
