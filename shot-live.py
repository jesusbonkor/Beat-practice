#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""배포된 라이브 사이트 화면 캡처"""
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "https://jesusbonkor.github.io/Beat-practice/index.html")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
CHROME = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"

def shoot(page, name):
    page.screenshot(path=f"{OUT}/{name}.png")
    print("shot", name)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
    for (w, h, tag) in [(360, 760, "360"), (320, 640, "320"), (390, 844, "390")]:
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
        page = ctx.new_page()
        page.goto(BASE, wait_until="networkidle")
        page.wait_for_timeout(400)
        shoot(page, f"live-{tag}-1-cover")
        page.click("#coverStart")
        page.wait_for_timeout(300)
        shoot(page, f"live-{tag}-2-ex1")
        if tag == "360":
            page.click("#playBtn")
            page.wait_for_timeout(4300)
            shoot(page, "live-360-3-playing")
            page.click("#playBtn")
            page.wait_for_timeout(150)
            page.evaluate("() => window.__rb.go(5)")
            page.wait_for_timeout(300)
            shoot(page, "live-360-4-melody")
            page.click("#playBtn")
            page.wait_for_timeout(5200)
            shoot(page, "live-360-5-melody-playing")
            page.click("#playBtn")
            page.wait_for_timeout(150)
            page.evaluate("() => window.__rb.go(4)")
            page.wait_for_timeout(250)
            page.click('.checks button[data-check="clap"]')
            page.wait_for_timeout(150)
            shoot(page, "live-360-6-checked")
            page.click("#openGuide")
            page.wait_for_timeout(350)
            shoot(page, "live-360-7-guide")
            page.click("#sheetOk")
            page.wait_for_timeout(150)
            page.evaluate("() => window.__rb.go(7)")
            page.wait_for_timeout(250)
            shoot(page, "live-360-8-done")
        ctx.close()
    b.close()
print("done")
