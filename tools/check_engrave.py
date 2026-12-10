#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""빠른 조판 점검 — test-layout.py 의 ENGRAVE/SPACING JS 를 그대로 꺼내 실행한다."""
import os, re, sys
from playwright.sync_api import sync_playwright

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get('BASE', 'file://' + HERE + '/index.html')
W = int(os.environ.get('W', '360')); H = int(os.environ.get('H', '760'))

src = open(os.path.join(HERE, 'test-layout.py'), encoding='utf-8').read()
def grab(name):
    m = re.search(name + r' = r"""(.*?)"""', src, re.S)
    return m.group(1)

ENGRAVE = grab('ENGRAVE')
SPACING = grab('SPACING')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg = b.new_context(viewport={'width': W, 'height': H}, locale='ko-KR').new_page()
    pg.goto(BASE, wait_until='load'); pg.wait_for_timeout(300)
    pg.click('#coverStart'); pg.wait_for_timeout(250)
    if len(sys.argv) > 1 and sys.argv[1] == 'engrave':
        e = pg.evaluate(ENGRAVE)
        for k, v in e.items():
            if isinstance(v, list):
                print(k, v[0])
                for r in v[1][:6]: print('   ', r)
            else:
                print(k, v)
    if len(sys.argv) > 1 and sys.argv[1] == 'spacing':
        s = pg.evaluate(SPACING)
        for k, v in s.items():
            if isinstance(v, list):
                print(k, v[0])
                for r in v[1][:6]: print('   ', r)
            else:
                print(k, v)
    if len(sys.argv) == 1:
        e = pg.evaluate(ENGRAVE); s = pg.evaluate(SPACING)
        for tag, d in (('ENGRAVE', e), ('SPACING', s)):
            for k, v in d.items():
                if isinstance(v, list):
                    print(tag, k, v[0], v[1][:3])
    b.close()
