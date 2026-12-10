import os
from playwright.sync_api import sync_playwright
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT='/workspace/work/beat-practice-web/shots'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    pg=b.new_page(viewport={"width":420,"height":900}, device_scale_factor=2)
    pg.goto("file:///workspace/work/beat-practice-web/index.html"); pg.wait_for_timeout(400)
    pg.click("#coverStart"); pg.wait_for_timeout(300)
    i=pg.evaluate("() => window.__rb.pages.findIndex(p=>p.lesson.no===21)")
    pg.evaluate("n => window.__rb.go(n)", i); pg.wait_for_timeout(300)
    pg.click("#playBtn"); pg.wait_for_timeout(1900)
    pg.locator("#scoreWrap").screenshot(path=OUT+"/v6-on-l21.png")
    b.close()
