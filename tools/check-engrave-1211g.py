#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test-layout.py 의 조판(ENGRAVE)·간격(SPACING) 검사만 따로 돌린다."""
import os, re, json, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'test-layout.py'), encoding='utf-8').read()

def grab(name):
    m = re.search(name + r'\s*=\s*r"""(.*?)"""', src, re.S)
    return m.group(1)

ENGRAVE = grab('ENGRAVE'); SPACING = grab('SPACING')
BASE = 'file:///workspace/work/beat-practice-web/index.html'
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
ONLY = os.environ.get('ONLY', 'both')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 360, 'height': 760}, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until='load'); pg.wait_for_timeout(400)
    pg.click('#coverStart'); pg.wait_for_timeout(400)
    if ONLY in ('both', 'eng'):
        r = pg.evaluate(ENGRAVE)
        print('ENGRAVE n=%s systems=%s heads=%s dots=%s' % (r['n'], r['systems'], r['heads'], r['dots']))
        for k, v in r.items():
            if isinstance(v, list) and v[0]:
                print(' !!', k, v[0], json.dumps(v[1], ensure_ascii=False)[:600])
    if ONLY in ('both', 'sp'):
        r = pg.evaluate(SPACING)
        print('SPACING sys=%s rings=%s' % (r['sys'], r['rings']))
        for k, v in r.items():
            if isinstance(v, list) and v[0]:
                print(' !!', k, v[0], json.dumps(v[1], ensure_ascii=False)[:900])
    print('errs', errs[:2])
    b.close()
