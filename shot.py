#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""화면 확인용 스크린샷 (개발 중 눈으로 보기)"""
import os, sys, json
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://127.0.0.1:8821/index.html")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
os.makedirs(OUT, exist_ok=True)

W = int(os.environ.get("W", "360"))
H = int(os.environ.get("H", "760"))
SCALE = float(os.environ.get("SCALE", "1"))
TAG = os.environ.get("TAG", f"{W}")
STEPS = os.environ.get("STEPS", "cover,0,1,2,3,4,5,6,7,guide").split(",")
ERRS = []

with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell",
        args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, locale="ko-KR")
    page = ctx.new_page()
    page.on("pageerror", lambda e: ERRS.append("pageerror: %s" % e))
    page.on("console", lambda m: ERRS.append("console.%s: %s" % (m.type, m.text)) if m.type == "error" else None)
    page.goto(BASE, wait_until="networkidle")
    if SCALE != 1:
        page.add_style_tag(content="html{font-size:%d%% !important}" % round(SCALE * 100))
    page.wait_for_timeout(350)

    for st in STEPS:
        if st == "cover":
            page.screenshot(path=f"{OUT}/{TAG}-cover.png")
        elif st == "guide":
            page.click("#openGuide")
            page.wait_for_timeout(320)
            page.screenshot(path=f"{OUT}/{TAG}-guide.png")
            page.click("#sheetOk")
            page.wait_for_timeout(200)
        else:
            if page.is_hidden("#practice"):
                page.click("#coverStart")
                page.wait_for_timeout(300)
            page.evaluate("(i) => window.__rb.go(i)", int(st))
            page.wait_for_timeout(260)
            page.screenshot(path=f"{OUT}/{TAG}-ex{st}.png")
        print(st, "shot")
    b.close()

print(json.dumps({"errors": ERRS}, ensure_ascii=False))
