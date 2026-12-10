import os, json
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
URL="https://jesusbonkor.github.io/Beat-practice/?v=20261211c"
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shots')
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const fs=parseFloat(getComputedStyle(el).fontSize); if (fs) el.style.fontSize=(fs*z).toFixed(1)+'px'; }); }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=['--no-sandbox'])
    for W,H,z,tag in [(360,740,1.0,'세로360'),(360,740,1.45,'세로360-글자1.45')]:
        pg=b.new_page(viewport={'width':W,'height':H}, device_scale_factor=2, locale='ko-KR')
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(500)
        pg.click('#coverStart'); pg.wait_for_timeout(400)
        if z!=1.0:
            pg.evaluate(ZOOM,z); pg.evaluate("() => window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(500)
        i=pg.evaluate("""()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.lesson.no===9&&p.item.kind==='song')return k;}return -1;}""")
        pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(500)
        pg.screenshot(path=f"{OUT}/라이브-1211c-{tag}-9과응용.png")
        print(tag, json.dumps(pg.evaluate("""()=>{const sw=document.getElementById('scoreWrap');
          const svgs=[...sw.querySelectorAll('svg.sys')];
          const vis=svgs.filter(s=>{const r=s.getBoundingClientRect(),b=sw.getBoundingClientRect();return r.top>=b.top-3&&r.bottom<=b.bottom+3;}).length;
          return {sys:svgs.length, vis:vis, h:Math.round(sw.clientHeight), sh:sw.scrollHeight};}"""), ensure_ascii=False), 'err', errs[:1])
        pg.close()
    b.close()
