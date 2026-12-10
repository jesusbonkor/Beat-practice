import os
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"shots")
JOBS=[(21,0,'v4-l21'),(5,0,'v4-l5'),(8,0,'v4-l8'),(10,0,'v4-l10'),(2,0,'v4-l2'),(9,0,'v4-l9')]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":360,"height":760}, device_scale_factor=3)
    errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///workspace/work/beat-practice-web/index.html")
    pg.wait_for_timeout(350)
    pg.click("#coverStart"); pg.wait_for_timeout(250)
    for lesson, idx, tag in JOBS:
        i = pg.evaluate("""([ln, idx]) => {
          const P = window.__rb.pages; let list = [];
          P.forEach((p,i)=>{ if (p.lesson.no===ln) list.push(i); });
          return list[Math.min(idx, list.length-1)];
        }""", [lesson, idx])
        pg.evaluate("n => window.__rb.go(n)", i)
        pg.wait_for_timeout(250)
        pg.locator("#scoreWrap").screenshot(path=f"{OUT}/{tag}-score.png")
        pg.screenshot(path=f"{OUT}/{tag}.png")
    print('errors', errs)
    b.close()
