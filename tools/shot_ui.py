import sys, os
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"shots")
TAG=os.environ.get("TAG","ui")
ZOOM=float(os.environ.get("TXZ","1.45"))
W=int(os.environ.get("W","360")); H=int(os.environ.get("H","740"))
LESSON=int(os.environ.get("LESSON","6"))
STAGE=int(os.environ.get("STAGE","12"))
# 삼성 인터넷 '글자 크게' 흉내 — 제 나름의 font-size 를 가진 요소만 키운다(상속분은 한 번만)
ZOOMJS="""(z)=>{
  const list=[];
  document.querySelectorAll('#practice *').forEach(el=>{
    if (el.ownerSVGElement) return;          /* SVG 글자는 악보 좌표라 건드리지 않는다 */
    const fs=parseFloat(getComputedStyle(el).fontSize);
    const pf=el.parentElement?parseFloat(getComputedStyle(el.parentElement).fontSize):fs;
    if(fs && Math.abs(fs-pf)>0.05) list.push([el,fs]);
  });
  list.forEach(([el,fs])=>{ el.style.fontSize=(fs*z).toFixed(1)+'px'; });
}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":W,"height":H}, device_scale_factor=2.2)
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///workspace/work/beat-practice-web/index.html")
    pg.wait_for_timeout(350)
    pg.click("#coverStart"); pg.wait_for_timeout(250)
    idx=pg.evaluate("""([ln,si])=>{const P=window.__rb.pages;let l=[];P.forEach((p,i)=>{if(p.lesson.no===ln)l.push(i);});return l[Math.min(si,l.length-1)];}""",[LESSON,STAGE])
    pg.evaluate("n=>window.__rb.go(n)", idx)
    if ZOOM>1:
        pg.evaluate(ZOOMJS, ZOOM); pg.wait_for_timeout(220)
        pg.evaluate("()=>window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(320)
    info=pg.evaluate("""()=>{const sw=document.getElementById('scoreWrap').getBoundingClientRect();
      const svg=document.querySelector('#scoreWrap svg.sys'); const r=svg?svg.getBoundingClientRect():null;
      const pr=document.getElementById('practice');
      return {scoreBox:[Math.round(sw.width),Math.round(sw.height)], svg:[r?Math.round(r.width):0,r?Math.round(r.height):0],
              tight:pr.className, zoom:pr.style.zoom||'1', docH:document.documentElement.scrollHeight, winH:innerHeight,
              pScroll:[pr.scrollHeight, pr.clientHeight]};}""")
    print(info)
    pg.screenshot(path=f"{OUT}/{TAG}-full.png")
    print('errors',errs)
    b.close()
