import os, json
from playwright.sync_api import sync_playwright
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W,H in [(197,427),(360,740)]:
        ctx = b.new_context(viewport={'width':W,'height':H}, device_scale_factor=2)
        pg = ctx.new_page(); pg.goto('file:///workspace/work/beat-practice-web/index.html', wait_until='networkidle')
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        i = pg.evaluate("""(t)=>{const P=window.__rb.pages;let x=-1;P.forEach((p,k)=>{if(p.item.title===t&&x<0)x=k;});return x;}""", '거꾸로 점리듬')
        pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(500)
        out = pg.evaluate("""() => {
          const p = window.__rb.cur();
          const sys = p.systems[0];
          const mapped = sys.cells.map(c => ({t: c.t - c.m*4, dur: c.d, rest: c.s==null, step: c.s, m: c.m - (sys.measureNo-1)}));
          const res = [];
          [0.6,0.72,0.84,1.0,1.15,1.3,1.45,1.6].forEach(k => {
            const o = RBScore.system(mapped, {type:'staff', wide:false, big:true, size:k, vbW:342,
              first:sys.first, measures:sys.measures, measureNo:sys.measureNo, index0:sys.index0, melody:true, last:true});
            res.push({k, tight:!!o.tight, H:Math.round(o.height)});
          });
          return {res, box: document.getElementById('scoreWrap').clientHeight, w: document.getElementById('scoreWrap').clientWidth,
                  cur: {k:p._k, vbW:p._vbW, base:p._baseW, boxH:p._boxH, need2:p._need2, slot:p._slotH, hMax:p._hMax, per:p._per}, nSys:p.systems.length};
        }""")
        print(W,H,json.dumps(out, ensure_ascii=False, indent=1))
        ctx.close()
    b.close()
