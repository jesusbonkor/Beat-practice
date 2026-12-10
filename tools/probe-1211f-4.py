import os, json
from playwright.sync_api import sync_playwright
CH = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')
Q = r"""() => {
  const pr = document.getElementById('progress'), inst = document.getElementById('instChip');
  const a = pr.getBoundingClientRect(), b = inst.getBoundingClientRect();
  const ctl = ['playBtn','repBtn','bpmSeg','metroBtn'].map(id=>{const e=document.getElementById(id),r=e.getBoundingClientRect();
    return {id,w:+r.width.toFixed(1),h:+r.height.toFixed(1),cut:e.scrollWidth-e.clientWidth};});
  return {txt:pr.textContent, pr:[pr.scrollWidth,pr.clientWidth], gap:+(b.left-a.right).toFixed(1),
    doc:[document.scrollingElement.scrollWidth, innerWidth], ctl, score:+(document.getElementById('scoreWrap').clientHeight/innerHeight*100).toFixed(1)};
}"""
for W,H in [(190,420),(197,427),(210,480),(240,520),(288,560)]:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CH, args=['--no-sandbox'])
        ctx = b.new_context(viewport={'width':W,'height':H}, device_scale_factor=2)
        pg = ctx.new_page(); pg.goto('file:///workspace/work/beat-practice-web/index.html', wait_until='networkidle')
        pg.click('#coverStart'); pg.wait_for_timeout(300)
        # 마지막 과(21) 마지막 화면 = 가장 긴 제목
        n = pg.evaluate("() => window.__rb.pages.length - 1")
        pg.evaluate('n=>window.__rb.go(n)', n); pg.wait_for_timeout(600)
        print(W,H,'21과끝', json.dumps(pg.evaluate(Q), ensure_ascii=False))
        i = pg.evaluate("""()=>{const P=window.__rb.pages;let x=-1;P.forEach((p,k)=>{if(p.lesson.no===11&&p.item.title==='거꾸로 점리듬'&&x<0)x=k;});return x;}""")
        pg.evaluate('n=>window.__rb.go(n)', i); pg.wait_for_timeout(500)
        print(W,H,'11과3', json.dumps(pg.evaluate(Q), ensure_ascii=False))
        ctx.close(); b.close()
