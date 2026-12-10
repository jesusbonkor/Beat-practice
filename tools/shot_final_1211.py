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
def find(pg, title):
    return pg.evaluate("""(t)=>{const P=window.__rb.pages;let i=-1;P.forEach((p,k)=>{if(p.item.title.indexOf(t)>=0)i=k;});return i;}""", title)

with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CH,args=["--no-sandbox"])

    # 악보만 크게 (갈고리 확인)
    pg=b.new_page(viewport={"width":360,"height":740}, device_scale_factor=4)
    pg.goto("file:///workspace/work/beat-practice-web/index.html"); pg.wait_for_timeout(400)
    pg.click("#coverStart"); pg.wait_for_timeout(250)
    for title, name in [("점4분음표의 길이","수정후-9과-점4분음표-8분음표-악보"),
                        ("쉼표가 박 중간에","수정후-9과-쉼표-박-중간에-악보"),
                        ("둘과 넷 비교","수정후-12과-16분음표-악보"),
                        ("솔과 라","수정후-12과-16분음표-단독-악보")]:
        i=find(pg,title)
        if i<0: print("miss",title); continue
        pg.evaluate("n=>window.__rb.go(n)",i); pg.wait_for_timeout(280)
        pg.locator("#scoreWrap").screenshot(path=f"{OUT}/{name}.png")
    pg.close()

    # 연습 화면 (실기기 크기 + 글자 1.45배)
    for (w,h,z,title,tag) in [(360,740,1.45,"쉼표가 박 중간에","수정후-360x740-글자1.45배-연습화면"),
                              (360,740,1.45,"둘과 넷 비교","수정후-360x740-글자1.45배-12과"),
                              (360,740,1.0,"점4분음표의 길이","수정후-360x740-보통글자-9과"),
                              (280,480,1.35,"둘과 넷 비교","수정후-280x480-글자1.35배"),
                              (760,360,1.0,"둘과 넷 비교","수정후-가로-760x360")]:
        pg=b.new_page(viewport={"width":w,"height":h}, device_scale_factor=2.2)
        pg.goto("file:///workspace/work/beat-practice-web/index.html"); pg.wait_for_timeout(400)
        pg.click("#coverStart"); pg.wait_for_timeout(250)
        i=find(pg,title); pg.evaluate("n=>window.__rb.go(n)",i)
        if z>1:
            pg.evaluate(ZOOMJS,z); pg.wait_for_timeout(200)
            pg.evaluate("()=>window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(320)
        pg.screenshot(path=f"{OUT}/{tag}.png"); pg.close()
    b.close()
print("ok")
