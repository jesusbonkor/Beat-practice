import os, json
from playwright.sync_api import sync_playwright
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
    for W,H in [(360,640),(288,560),(197,427)]:
        ctx = b.new_context(viewport={'width':W,'height':H}, device_scale_factor=2)
        pg = ctx.new_page(); pg.goto('file:///workspace/work/beat-practice-web/index.html', wait_until='networkidle')
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        i = pg.evaluate("""()=>{const P=window.__rb.pages;let x=-1;P.forEach((p,k)=>{if(p.lesson.no===11&&p.item.title==='거꾸로 점리듬'&&x<0)x=k;});return x;}""")
        pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(600)
        out = pg.evaluate("""() => {
          const p = window.__rb.cur(); const sys = p.systems[0];
          const mapped = sys.cells.map(c => ({t: c.t - c.m*4, dur: c.d, rest: c.s==null, step: c.s, m: c.m - (sys.measureNo-1)}));
          const rows = [];
          // emulate app fit: slot/availW from box
          const box = document.getElementById('scoreWrap');
          const availW = box.clientWidth - 4, availH = box.clientHeight - 4;
          const per = p.systems.length >= 2 ? 2 : 1;
          const slotH = Math.floor((availH - 2*(per-1))/per);
          [0.6,0.8,1.0,1.15,1.3,1.45,1.6].forEach(k => {
            const base = 316;
            const h0 = RBScore.system(mapped, {type:'staff',wide:false,big:true,size:k,vbW:base,first:sys.first,measures:sys.measures,measureNo:sys.measureNo,index0:sys.index0,melody:true,last:true}).height;
            const w = Math.round(h0*availW/slotH);
            const o = RBScore.system(mapped, {type:'staff',wide:false,big:true,size:k,vbW:w,first:sys.first,measures:sys.measures,measureNo:sys.measureNo,index0:sys.index0,melody:true,last:true});
            const staff = 4*o.dbg.s*availW/o.dbg.vbW;
            rows.push({k, H:h0, w, tight:o.tight, d:o.dbg, staff:+staff.toFixed(1)});
          });
          return {availW, slotH, rows, cur:{k:p._k, vbW:p._vbW, hMax:p._hMax, boxH:p._boxH}};
        }""")
        print('==', W, H); print(json.dumps(out, ensure_ascii=False))
        ctx.close()
    b.close()
