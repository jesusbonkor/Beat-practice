import os, json
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':760,'height':360}, device_scale_factor=2, locale='ko-KR')
    pg.goto('file:///workspace/work/beat-practice-web/index.html'); pg.wait_for_timeout(300)
    pg.click('#coverStart'); pg.wait_for_timeout(300)
    # 1마디짜리 항목 찾기
    r=pg.evaluate("""()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.item.measures.length===1)return k;}return -1;}""")
    print('one-measure page', r)
    if r>=0:
        pg.evaluate('n=>window.__rb.go(n)', r); pg.wait_for_timeout(400)
        print(json.dumps(pg.evaluate("""()=>{const sw=document.getElementById('scoreWrap');
          const s=sw.querySelector('svg.sys'); const r2=s.getBoundingClientRect(), b2=sw.getBoundingClientRect();
          return {item:window.__rb.cur().item.title, vb:[+s.viewBox.baseVal.width,+s.viewBox.baseVal.height],
                  w:Math.round(r2.width),h:Math.round(r2.height),box:[Math.round(b2.width),Math.round(b2.height)],
                  pages:document.querySelectorAll('.score-page').length};}"""), ensure_ascii=False))
        pg.screenshot(path='shots/1211c-가로760-1마디.png')
    b.close()
