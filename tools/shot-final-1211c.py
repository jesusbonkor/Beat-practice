import os, sys
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
URL=sys.argv[1] if len(sys.argv)>1 else 'file:///workspace/work/beat-practice-web/index.html'
PFX=sys.argv[2] if len(sys.argv)>2 else '1211c'
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'shots')
ZOOM = """(z) => { document.querySelectorAll('*').forEach(el => { const fs=parseFloat(getComputedStyle(el).fontSize); if (fs) el.style.fontSize=(fs*z).toFixed(1)+'px'; }); }"""
def goto_item(pg, js):
    i=pg.evaluate(js)
    pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(450)
    return i

with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=['--no-sandbox'])
    # ── 가로 760x360 글자 1.45 (brief 지정)
    pg=b.new_page(viewport={'width':760,'height':360}, device_scale_factor=2, locale='ko-KR')
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(500)
    pg.click('#coverStart'); pg.wait_for_timeout(400)
    pg.evaluate(ZOOM,1.45); pg.evaluate("() => window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(500)
    goto_item(pg, """()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.lesson.no===9&&p.item.kind==='song')return k;}return 0;}""")
    pg.screenshot(path=f"{OUT}/{PFX}-가로760-9과응용.png")
    # 재생 중 3~4마디 (둘째 쪽으로 자동 추적)
    pg.evaluate("() => { const s = window.__rb.cur().systems; window.__rb.follow(s[2].index0); }")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f"{OUT}/{PFX}-가로760-9과응용-3-4마디.png")
    print('3-4 scrollTop', pg.evaluate("()=>Math.round(document.getElementById('scoreWrap').scrollTop)"),
          'h', pg.evaluate("()=>Math.round(document.getElementById('scoreWrap').clientHeight)"))
    # 9과 6단계
    i6=pg.evaluate("""()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.lesson.no===9&&p.stageI===5)return k;}return -1;}""")
    if i6<0: i6=pg.evaluate("""()=>{const P=window.__rb.pages;let l=[];P.forEach((p,k)=>{if(p.lesson.no===9)l.push(k)});return l[l.length-1];}""")
    pg.evaluate('n=>window.__rb.go(n)', i6); pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/{PFX}-가로760-9과6단계.png")
    print('stage6 item', pg.evaluate("()=>window.__rb.cur().stage.label+' / '+window.__rb.cur().item.title"), 'err', errs[:2])
    pg.close()

    # ── 좁은 세로 280x560 (삼성 인터넷 좁은 화면)
    pg=b.new_page(viewport={'width':280,'height':560}, device_scale_factor=2, locale='ko-KR')
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(400)
    pg.click('#coverStart'); pg.wait_for_timeout(350)
    goto_item(pg, """()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.lesson.no===9&&p.item.kind==='song')return k;}return 0;}""")
    pg.screenshot(path=f"{OUT}/{PFX}-세로280-9과응용.png")
    pg.close()

    # ── 세로 360x740 (글자 1.0 / 1.45)
    for z,tag in [(1.0,'세로360'),(1.45,'세로360-글자1.45')]:
        pg=b.new_page(viewport={'width':360,'height':740}, device_scale_factor=2, locale='ko-KR')
        pg.goto(URL, wait_until='load'); pg.wait_for_timeout(400)
        pg.click('#coverStart'); pg.wait_for_timeout(350)
        if z!=1.0:
            pg.evaluate(ZOOM,z); pg.evaluate("() => window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(450)
        goto_item(pg, """()=>{const P=window.__rb.pages;for(let k=0;k<P.length;k++){const p=P[k];if(p.lesson.no===9&&p.item.kind==='song')return k;}return 0;}""")
        pg.screenshot(path=f"{OUT}/{PFX}-{tag}-9과응용.png")
        print(tag, pg.evaluate("""()=>{const sw=document.getElementById('scoreWrap');
            const svgs=[...sw.querySelectorAll('svg.sys')];
            const vis=svgs.filter(s=>{const r=s.getBoundingClientRect(),b=sw.getBoundingClientRect();return r.top>=b.top-3&&r.bottom<=b.bottom+3;}).length;
            return {sys:svgs.length, vis:vis, scroll:(sw.scrollHeight>sw.clientHeight+2), h:Math.round(sw.clientHeight)};}"""))
        pg.close()
    b.close()
