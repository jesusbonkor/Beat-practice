import os, json
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
URL="https://jesusbonkor.github.io/Beat-practice/?v=20261211c"
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shots')
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const fs=parseFloat(getComputedStyle(el).fontSize); if (fs) el.style.fontSize=(fs*z).toFixed(1)+'px'; }); }"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':760,'height':360}, device_scale_factor=2, locale='ko-KR')
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until='networkidle'); pg.wait_for_timeout(600)
    print('title', pg.title())
    pg.click('#coverStart'); pg.wait_for_timeout(500)
    pg.evaluate(ZOOM,1.45); pg.evaluate("() => window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(600)
    i=pg.evaluate("""()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.lesson.no===9&&p.item.kind==='song')return k;}return -1;}""")
    pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/라이브-1211c-가로760-9과응용.png")
    info=pg.evaluate("""()=>{const sw=document.getElementById('scoreWrap'), card=document.getElementById('card');
      const R=e=>e.getBoundingClientRect(); const sr=R(sw), cr=R(card), tr=R(card.querySelector('.controls'));
      const inner=sr.width+tr.width+5;
      return {score:+(sr.width/inner).toFixed(3), ctl:+(tr.width/inner).toFixed(3),
              pages:document.querySelectorAll('.score-page').length,
              per:[...document.querySelectorAll('.score-page')].map(p=>p.querySelectorAll('svg.sys').length),
              h:Math.round(sr.height)};}""")
    print('layout', json.dumps(info, ensure_ascii=False))
    # 실제 재생 → 3~4마디로 저절로 넘어가는지
    pg.click('#playBtn'); pg.wait_for_timeout(1000)
    for k in range(20):
        pg.wait_for_timeout(1000)
        st=pg.evaluate("""()=>{const sw=document.getElementById('scoreWrap');
           const on=sw.querySelector('.beat.on'); const sys=on&&on.closest('svg');
           const idx=[...sw.querySelectorAll('svg.sys')].indexOf(sys);
           return {top:Math.round(sw.scrollTop), sys:idx, status:document.getElementById('statusTxt').textContent};}""")
        if st['sys']>=2:
            break
    print('play', json.dumps(st, ensure_ascii=False))
    pg.screenshot(path=f"{OUT}/라이브-1211c-가로760-9과응용-3-4마디.png")
    pg.click('#playBtn'); pg.wait_for_timeout(400)
    # 9과 6단계
    i6=pg.evaluate("""()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.lesson.no===9&&p.stageI===5)return k;}return -1;}""")
    pg.evaluate('n=>window.__rb.go(n)', i6); pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/라이브-1211c-가로760-9과6단계.png")
    print('6단계', pg.evaluate("()=>window.__rb.cur().stage.label+' / '+window.__rb.cur().item.title"), 'err', errs[:2])
    pg.close()
    b.close()
