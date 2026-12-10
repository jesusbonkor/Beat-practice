import os
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"shots")
URL="https://jesusbonkor.github.io/Beat-practice/"
JOBS=[(360,760,"m"),(1280,800,"d")]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=["--no-sandbox"])
    for W,H,tag in JOBS:
        pg=b.new_page(viewport={"width":W,"height":H}, device_scale_factor=2, locale="ko-KR")
        errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_timeout(500)
        pg.screenshot(path=f"{OUT}/live-{tag}-cover.png")
        pg.click("#coverPicker"); pg.wait_for_timeout(400)
        pg.screenshot(path=f"{OUT}/live-{tag}-picker.png")
        pg.click("#pickerClose"); pg.wait_for_timeout(200)
        pg.click("#coverStart"); pg.wait_for_timeout(300)
        for ln,name in [(1,"l1"),(10,"l10"),(21,"l21")]:
            i=pg.evaluate("""(ln) => { const P=window.__rb.pages; let l=[]; P.forEach((p,i)=>{ if(p.lesson.no===ln) l.push(i); }); return l[0]; }""", ln)
            pg.evaluate("n => window.__rb.go(n)", i); pg.wait_for_timeout(300)
            pg.screenshot(path=f"{OUT}/live-{tag}-{name}.png")
        print(tag, 'errors', errs[:3], 'pages', pg.evaluate('window.__rb.pages.length'))
        pg.close()
    b.close()
