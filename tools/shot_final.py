#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""수정 확인용 최종 스크린샷 — 세로 화면에서 악보와 단추 크기를 한 번에 찍는다.

usage: python3 tools/shot_final.py <접두어>
"""
import os, sys
from playwright.sync_api import sync_playwright

CH = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'shots')
SRC = os.environ.get('SRC', 'file:///workspace/work/beat-practice-web/index.html')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'final'
JOBS = [('9과-점4분음표-길이', 9, '점4분음표의 길이'),
        ('12과-점8분음표', 12, '8분과 16분 섞기'),
        ('14과-4분-셋잇단', 14, '둘씩 묶으면 4분 셋잇단')]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for (name, no, title) in JOBS:
        pg = b.new_page(viewport={'width': 360, 'height': 740}, device_scale_factor=3, locale='ko-KR')
        pg.goto(SRC, wait_until='load'); pg.wait_for_timeout(450)
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        i = pg.evaluate("""([no, q]) => { const P = window.__rb.pages;
            for (let i = 0; i < P.length; i++) { const p = P[i];
              if (p.lesson.no === no && (p.item.title || '').indexOf(q) >= 0) return i; }
            for (let i = 0; i < P.length; i++) if (P[i].lesson.no === no) return i; return -1; }""", [no, title])
        pg.evaluate('n => window.__rb.go(n)', i)
        pg.wait_for_timeout(350)
        pg.screenshot(path='%s/%s-%s-화면.png' % (OUT, TAG, name))
        pg.locator('#scoreWrap').screenshot(path='%s/%s-%s-악보.png' % (OUT, TAG, name))
        pg.close()
    # 단추 크기 확인용 — 표지와 연습 화면
    pg = b.new_page(viewport={'width': 360, 'height': 740}, device_scale_factor=3, locale='ko-KR')
    pg.goto(SRC, wait_until='load'); pg.wait_for_timeout(450)
    pg.screenshot(path='%s/%s-표지-360x740.png' % (OUT, TAG))
    pg.click('#coverStart'); pg.wait_for_timeout(400)
    pg.screenshot(path='%s/%s-연습-360x740.png' % (OUT, TAG))
    pg.close()
    pg = b.new_page(viewport={'width': 280, 'height': 560}, device_scale_factor=3, locale='ko-KR')
    pg.goto(SRC, wait_until='load'); pg.wait_for_timeout(450)
    pg.click('#coverStart'); pg.wait_for_timeout(400)
    pg.screenshot(path='%s/%s-연습-280x560.png' % (OUT, TAG))
    pg.close()
    b.close()
print('ok')
