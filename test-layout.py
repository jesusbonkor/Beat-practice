#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""레이아웃·동작 검수 (Playwright)

- 320/360/390 세로, 760×360 가로, 1280×800 데스크톱에서
  문서 가로 넘침, 단추 잘림, 악보 가로 넘침, JS 오류가 없는지
- 21과 전체(181화면)를 돌며 카드 안 요소가 카드 밖으로 나가지 않는지
- 21과 전체(181화면·479시스템) 악보 조판 검사
  (a) 단선 리듬보의 마디줄·겹세로줄이 그은 줄(lineY) 가운데에 걸치는지
  (b) 마디줄·겹세로줄이 음표머리·기둥·점·갈고리·쉼표·덧줄과 하나도 겹치지 않는지
  (c) 4/4·오른괄호(clef)가 음표와 겹치지 않는지
- 이전/다음·단계 이동·과 이동·체크 저장·새로고침 뒤 복원
"""
import os, sys, json
from playwright.sync_api import sync_playwright

BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
fails, notes = [], []


def check(tag, ok, msg=''):
    notes.append(('OK  ' if ok else '!!  ') + '[%s] %s' % (tag, msg))
    if not ok:
        fails.append('%s: %s' % (tag, msg))


ENGRAVE = r"""
() => {
  const pages = window.__rb.pages;
  const bad = { centre: [], span: [], overlap: [], mark: [], inkText: [], clip: [] };
  const TOL = 0.05;
  const sw = el => {
    const cs = getComputedStyle(el);
    return cs.stroke && cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) : 0;
  };
  let systems = 0;
  for (let n = 0; n < pages.length; n++) {
    window.__rb.go(n);
    const svgs = document.querySelectorAll('#scoreWrap svg.sys');
    svgs.forEach((svg, si) => {
      const vb = svg.viewBox.baseVal;
      const sr = svg.getBoundingClientRect();
      const k = sr.width / vb.width;
      if (!k) return;
      systems++;
      const box = el => {
        const r = el.getBoundingClientRect();
        const h = sw(el) / 2;
        return { x0: (r.left - sr.left) / k - h, y0: (r.top - sr.top) / k - h,
                 x1: (r.right - sr.left) / k + h, y1: (r.bottom - sr.top) / k + h };
      };
      const tag = pages[n].lesson.no + '과 ' + (pages[n].item.no || '') + ' ' + pages[n].item.title + ' sys' + si;
      const lines = [...svg.querySelectorAll('line.sf-line')];
      const rhythm = lines.length === 1;          /* 단선 리듬보 */
      const ly = rhythm ? +lines[0].getAttribute('y1') : null;
      const bars = [...svg.querySelectorAll('line.sf-bar,line.sf-bar-thick')];
      bars.forEach(b => {
        const y1 = +b.getAttribute('y1'), y2 = +b.getAttribute('y2');
        if (rhythm) {
          if (Math.abs((y1 + y2) / 2 - ly) >= 1) bad.centre.push([tag, b.getAttribute('class'), y1, y2, ly]);
          if (y1 > ly - 10 || y2 < ly + 10) bad.span.push([tag, b.getAttribute('class'), y1, y2, ly]);
        } else {
          if (Math.abs(y1 - +lines[0].getAttribute('y1')) > 0.6 || Math.abs(y2 - +lines[4].getAttribute('y1')) > 0.6)
            bad.span.push([tag, b.getAttribute('class'), y1, y2]);
        }
      });
      const glyphs = [...svg.querySelectorAll('g.beat ellipse, g.beat line, g.beat circle, g.beat path, g.beat rect:not(.band), line.beam, path.breath')];
      const hit = (a, b) => {
        const ox = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0);
        const oy = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
        return (ox > TOL && oy > TOL) ? [ox, oy] : null;
      };
      const glyphBoxes = glyphs.map(g => [g.tagName + '.' + (g.getAttribute('class') || ''), box(g)]);
      bars.forEach(b => {
        const a = box(b);
        glyphBoxes.forEach(([name, gb]) => {
          const h = hit(a, gb);
          if (h) bad.overlap.push([tag, b.getAttribute('class'), name, +h[0].toFixed(1), +h[1].toFixed(1)]);
        });
      });
      [...svg.querySelectorAll('.sf-time, .sf-clef')].forEach(m => {
        const a = box(m);
        const name = m.getAttribute('class') || m.tagName;
        glyphBoxes.forEach(([gname, gb]) => {
          const h = hit(a, gb);
          if (h) bad.mark.push([tag, name, gname, +h[0].toFixed(1), +h[1].toFixed(1)]);
        });
      });

      /* (d) 기둥·갈고리·빔이 글자(박자 숫자·구음·마디 번호·셋잇단 '3')와 겹치지 않는지 */
      const inkEls = [...svg.querySelectorAll('g.beat line.stem, g.beat path.flag, line.beam')];
      const txtEls = [...svg.querySelectorAll('.bnum, .lyr, .sf-mnum, .tup-n')];
      const txtBoxes = txtEls.map(t => [t.getAttribute('class'), t.textContent, box(t)]);
      inkEls.forEach(el => {
        const a = box(el);
        const name = el.getAttribute('class') || 'ink';
        txtBoxes.forEach(([cname, ctext, tb]) => {
          const h = hit(a, tb);
          if (h) bad.inkText.push([tag, name, cname + ':' + ctext, +h[0].toFixed(1), +h[1].toFixed(1)]);
        });
      });
      /* (e) 기둥·갈고리·빔·글자가 악보(viewBox) 밖으로 나가지 않는지 */
      inkEls.concat(txtEls).forEach(el => {
        const a = box(el);
        if (a.x0 < -0.01 || a.y0 < -0.01 || a.x1 > vb.width + 0.01 || a.y1 > vb.height + 0.01) {
          bad.clip.push([tag, (el.getAttribute('class') || el.tagName) + ':' + (el.textContent || ''),
            +a.x0.toFixed(1), +a.y0.toFixed(1), +a.x1.toFixed(1), +a.y1.toFixed(1)]);
        }
      });
    });
  }
  const cut = (arr) => [arr.length, arr.slice(0, 3)];
  return { n: pages.length, systems: systems,
           centre: cut(bad.centre), span: cut(bad.span),
           overlap: cut(bad.overlap), mark: cut(bad.mark),
           inkText: cut(bad.inkText), clip: cut(bad.clip) };
}
"""

OVERFLOW = r"""
() => {
  const out = [];
  const de = document.scrollingElement;
  if (de.scrollWidth > innerWidth + 1) out.push(['doc', de.scrollWidth, innerWidth]);
  const card = document.getElementById('card');
  const cr = card.getBoundingClientRect();
  document.querySelectorAll('#card *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    if (r.left < cr.left - 2 || r.right > cr.right + 2) {
      out.push([el.tagName + '.' + (el.className.baseVal || el.className || ''), Math.round(r.left), Math.round(r.right), Math.round(cr.left), Math.round(cr.right)]);
    }
  });
  const sw = document.getElementById('scoreWrap');
  if (sw.scrollWidth > sw.clientWidth + 2) out.push(['score-x', sw.scrollWidth, sw.clientWidth]);
  const ids = ['playBtn', 'prevBtn', 'nextBtn', 'instChip', 'repBtn', 'bpmSeg'];
  ids.forEach(id => {
    const el = document.getElementById(id);
    const r = el.getBoundingClientRect();
    if (r.left < -1 || r.right > innerWidth + 1 || r.top < -1 || r.bottom > innerHeight + 1) {
      out.push(['offscreen:' + id, Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)]);
    }
  });
  return out;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for (W, H) in [(320, 640), (360, 760), (390, 844), (760, 360), (1280, 800)]:
        ctx = b.new_context(viewport={'width': W, 'height': H}, locale='ko-KR')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.goto(BASE, wait_until='load')
        page.wait_for_timeout(350)
        tag = '%dx%d' % (W, H)

        # 표지
        bad = page.evaluate("""() => {
          const out = [];
          const de = document.scrollingElement;
          if (de.scrollWidth > innerWidth + 1) out.push(['doc', de.scrollWidth]);
          ['coverStart','coverPicker','coverInst'].forEach(id => {
            const r = document.getElementById(id).getBoundingClientRect();
            if (r.left < -1 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1) out.push([id, Math.round(r.left), Math.round(r.right), Math.round(r.bottom)]);
          });
          return out;
        }""")
        check('표지 ' + tag, not bad, str(bad))

        # 21과 고르기
        page.click('#coverPicker')
        page.wait_for_timeout(250)
        bad = page.evaluate("() => { const d=document.scrollingElement; const l=document.getElementById('pickerList'); return [d.scrollWidth>innerWidth+1, l.scrollWidth>l.clientWidth+2]; }")
        check('과 고르기 ' + tag, not bad[0] and not bad[1], str(bad))
        page.click('#pickerClose')
        page.wait_for_timeout(150)

        # 전체 화면 순회
        page.click('#coverStart')
        page.wait_for_timeout(250)
        total = page.evaluate('window.__rb.pages.length')
        bads = []
        for i in range(total):
            page.evaluate('n => window.__rb.go(n)', i)
            page.wait_for_timeout(12)
            o = page.evaluate(OVERFLOW)
            if o:
                bads.append((i, o[:2]))
        check('전체 %d화면 넘침 ' % total + tag, not bads, str(bads[:3]))
        check('JS 오류 ' + tag, not errs, str(errs[:2]))
        ctx.close()

    # ── 21과 전체 악보 조판 검사 (181화면) ──
    ctx = b.new_context(viewport={'width': 360, 'height': 760}, locale='ko-KR')
    page = ctx.new_page()
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(300)
    page.click('#coverStart')
    page.wait_for_timeout(250)
    eng = page.evaluate(ENGRAVE)
    nc, c = eng['centre']
    check('마디줄 가운데(단선)', nc == 0, '%d화면 %d시스템 · 중심 벗어남 %d %s' % (eng['n'], eng['systems'], nc, c[:2]))
    ns, s = eng['span']
    check('마디줄 길이', ns == 0, '단선은 줄을 걸치고 오선은 위아래 줄까지 · 어긋남 %d %s' % (ns, s[:2]))
    no, o = eng['overlap']
    check('마디줄·음표 겹침 없음', no == 0, '겹침 %d %s' % (no, o[:2]))
    nm, m = eng['mark']
    check('4/4·오른괄호 여백', nm == 0, '겹침 %d %s' % (nm, m[:2]))
    ni, it = eng['inkText']
    check('기둥·갈고리·빔과 글자 겹침 없음', ni == 0, '겹침 %d %s' % (ni, it[:2]))
    ncl, cl = eng['clip']
    check('악보 밖으로 나감 없음', ncl == 0, '넘침 %d %s' % (ncl, cl[:2]))
    ctx.close()

    # 동작 검사 (360×760)
    ctx = b.new_context(viewport={'width': 360, 'height': 760}, locale='ko-KR')
    page = ctx.new_page()
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(300)
    page.click('#coverStart')
    page.wait_for_timeout(250)

    # 다음/이전
    p0 = page.evaluate('window.__rb.state.pos')
    page.click('#nextBtn')
    page.wait_for_timeout(120)
    p1 = page.evaluate('window.__rb.state.pos')
    check('다음', p1 == p0 + 1, '%d → %d' % (p0, p1))
    page.click('#prevBtn')
    page.wait_for_timeout(120)
    check('이전', page.evaluate('window.__rb.state.pos') == p0, '되돌아옴')

    # 단계 이동
    page.evaluate('window.__rb.go(0)')
    page.wait_for_timeout(100)
    btns = page.query_selector_all('#stages button')
    if len(btns) > 1:
        btns[1].click()
        page.wait_for_timeout(150)
        st = page.evaluate('window.__rb.cur().stageI')
        check('단계 이동', st == 1, 'stageI=%d' % st)

    # 체크 저장 + 새로고침 복원
    page.evaluate('window.__rb.go(0)')
    page.wait_for_timeout(120)
    page.click('#checks button[data-check="clap"]')
    page.wait_for_timeout(120)
    saved = page.evaluate("() => window.__rb.state.checks[window.__rb.pageId(window.__rb.cur())]")
    check('체크 저장', bool(saved and saved['clap']), str(saved))
    page.reload(wait_until='load')
    page.wait_for_timeout(400)
    page.click('#coverStart')
    page.wait_for_timeout(300)
    restored = page.evaluate("() => window.__rb.state.checks[window.__rb.pageId(window.__rb.cur())]")
    check('새로고침 복원', bool(restored and restored['clap']), str(restored))

    # 과 이동 (마지막 화면에서 '다음 과')
    pages = page.evaluate('window.__rb.pages.length')
    last1 = page.evaluate("() => { const P=window.__rb.pages; let n=0; P.forEach((p,i)=>{ if(p.lesson.no===1) n=i; }); return n; }")
    page.evaluate('n => window.__rb.go(n)', last1)
    page.wait_for_timeout(150)
    page.click('#nextBtn')
    page.wait_for_timeout(200)
    check('다음 과', page.evaluate('window.__rb.cur().lesson.no') == 2, 'lesson=%s' % page.evaluate('window.__rb.cur().lesson.no'))

    # 읽는 법 시트
    page.click('#openGuide')
    page.wait_for_timeout(250)
    vis = page.is_visible('#sheet .sheet-panel')
    check('읽는 법', vis, '시트 열림')
    page.click('#sheetOk')
    page.wait_for_timeout(150)

    ctx.close()
    b.close()

print('\n'.join(notes))
print('\n%d checks, %d failures' % (len(notes), len(fails)))
sys.exit(1 if fails else 0)
