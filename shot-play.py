#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""재생 중 화면(박자 하이라이트·불빛) 캡처"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://127.0.0.1:8821/index.html")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
CHROME = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
W = int(os.environ.get("W", "360")); H = int(os.environ.get("H", "760"))
TAG = os.environ.get("TAG", "play")
EX = int(os.environ.get("EX", "4"))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, locale="ko-KR")
    page = ctx.new_page()
    page.goto(BASE, wait_until="networkidle")
    page.click("#coverStart")
    page.wait_for_timeout(250)
    page.evaluate("(i) => window.__rb.go(i)", EX)
    page.wait_for_timeout(200)
    page.click("#playBtn")
    page.wait_for_timeout(1200)          # 예비 2박쯤
    page.screenshot(path=f"{OUT}/{TAG}-countin.png")
    page.wait_for_timeout(3100)          # 연주 1~2박
    page.screenshot(path=f"{OUT}/{TAG}-playing.png")
    b.close()
print("done")
