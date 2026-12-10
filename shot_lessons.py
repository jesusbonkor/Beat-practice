import sys, os
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"shots")
# (lesson, item index, tag)
JOBS=[(13,0,'l13a'),(13,7,'l13song'),(17,0,'l17a'),(21,0,'l21a'),(10,0,'l10a'),(7,0,'l7a')]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":360,"height":760}, device_scale_factor=2)
    errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///workspace/work/beat-practice-web/index.html")
    pg.wait_for_timeout(350)
    pg.click("#coverStart"); pg.wait_for_timeout(250)
    for lesson, idx, tag in JOBS:
        i = pg.evaluate("""([ln, idx]) => {
          const P = window.__rb.pages;
          let list = [];
          P.forEach((p,i)=>{ if (p.lesson.no===ln) list.push(i); });
          return list[Math.min(idx, list.length-1)];
        }""", [lesson, idx])
        pg.evaluate("n => window.__rb.go(n)", i)
        pg.wait_for_timeout(250)
        pg.screenshot(path=f"{OUT}/{tag}.png")
    print('errors', errs)
    b.close()
