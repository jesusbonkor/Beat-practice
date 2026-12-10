#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""화면 확인용 스크린샷"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://127.0.0.1:8765/")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
os.makedirs(OUT, exist_ok=True)
CHROME = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
W = int(os.environ.get("W", "360"))
H = int(os.environ.get("H", "760"))
TAG = os.environ.get("TAG", str(W))
STEPS = os.environ.get("STEPS", "cover,picker,0").split(",")
ERRS = []

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, locale="ko-KR")
    page = ctx.new_page()
    page.on("pageerror", lambda e: ERRS.append("pageerror: %s" % e))
    page.on("console", lambda m: ERRS.append("console.%s: %s" % (m.type, m.text)) if m.type == "error" else None)
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(300)

    for st in STEPS:
        if st == "cover":
            page.screenshot(path=f"{OUT}/{TAG}-cover.png")
        elif st == "picker":
            page.click("#coverPicker")
            page.wait_for_timeout(300)
            page.screenshot(path=f"{OUT}/{TAG}-picker.png")
            page.click("#pickerClose")
            page.wait_for_timeout(200)
        elif st == "guide":
            page.click("#coverStart")
            page.wait_for_timeout(300)
            page.click("#openGuide")
            page.wait_for_timeout(300)
            page.screenshot(path=f"{OUT}/{TAG}-guide.png")
            page.click("#sheetOk")
            page.wait_for_timeout(200)
        else:
            if page.is_visible("#cover"):
                page.click("#coverStart")
                page.wait_for_timeout(250)
            n = int(st)
            page.evaluate("n => window.__rb.go(n)", n)
            page.wait_for_timeout(250)
            page.screenshot(path=f"{OUT}/{TAG}-p{n}.png")
    print("errors:", ERRS)
    b.close()
