import os, json
from playwright.sync_api import sync_playwright
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
Q = r"""() => {
  const out=[];
  const svg = document.querySelector('#scoreWrap svg.sys');
  const vb = svg.viewBox.baseVal, sr = svg.getBoundingClientRect();
  const k = Math.min(sr.width/vb.width, sr.height/vb.height);
  const cw = vb.width*k, ch = vb.height*k, ox = sr.left+(sr.width-cw)/2, oy = sr.top+(sr.height-ch)/2;
  const bx = el => { const r = el.getBoundingClientRect(); return {x0:+((r.left-ox)/k).toFixed(1), y0:+((r.top-oy)/k).toFixed(1), x1:+((r.right-ox)/k).toFixed(1), y1:+((r.bottom-oy)/k).toFixed(1)}; };
  svg.querySelectorAll('text.tup-n, line.stem, path.flag, line.beam').forEach(el => out.push([el.getAttribute('class'), (el.textContent||''), bx(el)]));
  return {vb:[vb.width, vb.height], out};
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width':360,'height':760}, device_scale_factor=2)
    pg = ctx.new_page(); pg.goto('file:///workspace/work/beat-practice-web/index.html', wait_until='networkidle')
    pg.click('#coverStart'); pg.wait_for_timeout(300)
    i = pg.evaluate("""()=>{const P=window.__rb.pages;let x=-1;P.forEach((p,k)=>{if(p.lesson.no===16&&p.item.title.indexOf('빠른 셋')>=0&&x<0)x=k;});return x;}""")
    pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(700)
    print(json.dumps(pg.evaluate(Q), ensure_ascii=False))
    ctx.close(); b.close()
