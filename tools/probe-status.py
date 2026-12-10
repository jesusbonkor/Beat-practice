import os, json
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const fs=parseFloat(getComputedStyle(el).fontSize); if (fs) el.style.fontSize=(fs*z).toFixed(1)+'px'; }); }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':360,'height':740}, locale='ko-KR')
    pg.goto('file:///workspace/work/beat-practice-web/index.html'); pg.wait_for_timeout(300)
    pg.click('#coverStart'); pg.wait_for_timeout(300)
    pg.evaluate(ZOOM,1.45); pg.evaluate("() => window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(500)
    print(json.dumps(pg.evaluate("""()=>{
      const st=document.querySelector('.status'), tx=document.getElementById('statusTxt');
      const r1=st.getBoundingClientRect(), r2=tx.getBoundingClientRect();
      const cs=getComputedStyle(st);
      return {status:[Math.round(r1.top),Math.round(r1.bottom),Math.round(r1.height)],
              txt:[Math.round(r2.top),Math.round(r2.bottom),Math.round(r2.height)],
              font:cs.fontSize, lh:cs.lineHeight, maxh:cs.maxHeight, ov:cs.overflow, cls:document.getElementById('practice').className};
    }"""), ensure_ascii=False))
    b.close()
