import os
from playwright.sync_api import sync_playwright
CH="/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"shots")
ZOOMJS="""(z)=>{const l=[];document.querySelectorAll('#practice *').forEach(el=>{
  if(el.ownerSVGElement) return;
  const fs=parseFloat(getComputedStyle(el).fontSize);
  const pf=el.parentElement?parseFloat(getComputedStyle(el.parentElement).fontSize):fs;
  if(fs&&Math.abs(fs-pf)>0.05) l.push([el,fs]);});
  l.forEach(([el,fs])=>{el.style.fontSize=(fs*z).toFixed(1)+'px';});}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":360,"height":740}, device_scale_factor=2.2)
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("https://jesusbonkor.github.io/Beat-practice/?v=20261211a", wait_until="networkidle")
    pg.wait_for_timeout(600)
    pg.click("#coverStart"); pg.wait_for_timeout(350)
    idx=pg.evaluate("""()=>{const P=window.__rb.pages;let i=-1;P.forEach((p,k)=>{if(p.item.title.indexOf('쉼표가 박 중간에')>=0)i=k;});return i;}""")
    pg.evaluate("n=>window.__rb.go(n)",idx); pg.wait_for_timeout(400)
    pg.evaluate(ZOOMJS,1.45); pg.wait_for_timeout(250)
    pg.evaluate("()=>window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(400)
    info=pg.evaluate("""()=>{const sw=document.getElementById('scoreWrap').getBoundingClientRect();
      const f=document.querySelector('path.flag'); const s=document.querySelector('#scoreWrap svg.sys');
      return {box:[Math.round(sw.width),Math.round(sw.height)], flags:document.querySelectorAll('path.flag').length,
              flagT:f?f.getAttribute('transform'):null, vb:s?s.getAttribute('viewBox'):null, ver:document.querySelector('link[rel=stylesheet]').href};}""")
    print(info)
    pg.screenshot(path=f"{OUT}/라이브-360x740-글자1.45배-9과.png")
    pg2=b.new_page(viewport={"width":360,"height":740}, device_scale_factor=2.2)
    pg2.goto("https://jesusbonkor.github.io/Beat-practice/?v=20261211c", wait_until="networkidle")
    pg2.wait_for_timeout(600)
    pg2.click("#coverStart"); pg2.wait_for_timeout(350)
    i12=pg2.evaluate("""()=>{const P=window.__rb.pages;let i=-1;P.forEach((p,k)=>{if(p.item.title.indexOf('둘과 넷 비교')>=0)i=k;});return i;}""")
    pg2.evaluate("n=>window.__rb.go(n)",i12); pg2.wait_for_timeout(400)
    pg2.evaluate(ZOOMJS,1.45); pg2.wait_for_timeout(250)
    pg2.evaluate("()=>window.dispatchEvent(new Event('resize'))"); pg2.wait_for_timeout(400)
    pg2.screenshot(path=f"{OUT}/라이브-360x740-글자1.45배-12과.png")
    print("errors", errs)
    b.close()
