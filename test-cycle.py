#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""반복·교대 배지 — 악보를 가리지 않는지 / 카드 머리 높이가 늘지 않는지 (2026-12-11l)

검사:
 ① 배지 사각형이 악보(svg.sys) 와 1px 도 겹치지 않는다 — 세로 197·288·360(글자 1.45)·가로 760
    화면마다 '🎵 소리 + 박자' 와 '🥁 메트로놈만 · 혼자 불기' 둘 다, 181화면 전수.
 ② 배지가 붙어도 카드 머리 높이·악보 칸 높이가 그대로다(줄이 늘지 않는다).
 ③ 배지가 카드 밖으로 나가지 않고, 글자가 말줄임으로 잘리지 않는다.
 ④ 빠르기 표시(카드 머리 ♩ = n)가 지금 고른 빠르기와 늘 같다(♩72 단추 → ♩ = 72).
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')

ZOOM = """(z) => {
  const all = [...document.querySelectorAll('*')].map(el => [el, parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el, f]) => { if (f) el.style.fontSize = (f * z).toFixed(2) + 'px'; });
}"""

MEASURE = r"""
(mode) => {
  const chip = document.getElementById('cycleBadge');
  const head = document.querySelector('.card-head');
  const card = document.getElementById('card');
  const sw = document.getElementById('scoreWrap');
  const rep = document.getElementById('repBtn');
  const out = { ok: true, why: [] };
  const R = el => el.getBoundingClientRect();
  window.__rb.state.repeat = 'off';
  window.__rb.paintCycle(false, 1);
  const b0 = { head: R(head).height, score: R(sw).height, card: R(card).height };
  window.__rb.state.repeat = 'alternate';
  window.__rb.paintCycle(true, mode === 'solo' ? 2 : 1);
  if (chip.hidden) { out.ok = false; out.why.push('배지 안 보임'); return out; }
  const c = R(chip), cr = R(card), rr = R(rep), swr = R(sw);
  // ① 악보(svg.sys)와 1px 도 겹치지 않아야
  [...sw.querySelectorAll('svg.sys')].forEach((s, i) => {
    const r = R(s);
    const top = Math.max(r.top, swr.top), bot = Math.min(r.bottom, swr.bottom);
    if (bot <= top) return;
    if (!(c.right <= r.left + 1 || c.left >= r.right - 1 || c.bottom <= top + 1 || c.top >= bot - 1))
      out.why.push('악보와 겹침 sys' + i);
  });
  // ② 자리(높이·크기)가 그대로
  if (Math.abs(R(head).height - b0.head) > 1) out.why.push('머리 높이 차 ' + (R(head).height - b0.head).toFixed(1));
  if (Math.abs(R(sw).height - b0.score) > 1) out.why.push('악보칸 높이 차 ' + (R(sw).height - b0.score).toFixed(1));
  if (Math.abs(R(card).height - b0.card) > 1) out.why.push('카드 높이 차 ' + (R(card).height - b0.card).toFixed(1));
  // ③ 단추 안에 다 들어가고 글자가 잘리지 않아야
  if (c.left < rr.left - 1 || c.right > rr.right + 1 || c.top < rr.top - 1 || c.bottom > rr.bottom + 1)
    out.why.push('반복 단추 밖');
  if (chip.scrollWidth > chip.clientWidth + 1) out.why.push('글자 잘림');
  if (rep.scrollWidth > rep.clientWidth + 1) out.why.push('단추 내용 넘침');
  out.head = [Math.round(b0.head), Math.round(R(head).height)];
  out.score = [Math.round(b0.score), Math.round(R(sw).height)];
  out.chip = [Math.round(c.width), Math.round(c.height)];
  out.btn = [Math.round(rr.width), Math.round(rr.height)];
  out.text = (chip.innerText || '').trim();
  out.fs = parseFloat(getComputedStyle(chip).fontSize);
  out.small = chip.classList.contains('small');
  out.ok = out.why.length === 0;
  window.__rb.state.repeat = 'off';
  window.__rb.paintCycle(false, 1);
  return out;
}
"""

fails = []
def check(name, cond, detail=''):
    print(('  OK  ' if cond else '  FAIL') + ' ' + name + ('' if cond else '  ← ' + str(detail)))
    if not cond:
        fails.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])

    # ── ① 배지 겹침·머리 높이 (여러 화면 × 두 가지 배지 × 181화면) ──
    for (W, H, z, tag) in [(360, 740, 1.45, '세로 360×740 글자1.45'),
                           (360, 740, 1.0, '세로 360×740'),
                           (197, 427, 1.0, '세로 197×427'),
                           (197, 427, 1.45, '세로 197×427 글자1.45'),
                           (288, 560, 1.0, '세로 288×560'),
                           (280, 560, 1.45, '세로 280×560 글자1.45'),
                           (280, 560, 2.0, '세로 280×560 글자2.0'),
                           (250, 500, 2.0, '세로 250×500 글자2.0'),
                           (760, 360, 1.0, '가로 760×360'),
                           (760, 360, 1.45, '가로 760×360 글자1.45')]:
        ctx = b.new_context(viewport={'width': W, 'height': H}, locale='ko-KR')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until='load')
        page.wait_for_timeout(300)
        page.click('#coverStart')
        page.wait_for_timeout(250)
        if z != 1.0:
            page.evaluate(ZOOM, z)
            page.wait_for_timeout(150)
            page.evaluate("() => window.dispatchEvent(new Event('resize'))")
            page.wait_for_timeout(400)
        total = page.evaluate('window.__rb.pages.length')
        bad = {'sound': [], 'solo': []}
        sample = None
        for i in range(total):
            page.evaluate('n => window.__rb.go(n)', i)
            page.wait_for_timeout(10)
            for mode in ('sound', 'solo'):
                r = page.evaluate(MEASURE, mode)
                if not r['ok']:
                    bad[mode].append((i, page.evaluate('window.__rb.cur().lesson.no'),
                                      page.evaluate('window.__rb.cur().item.title'), r['why'][:3]))
                elif sample is None:
                    sample = r
        check('배지 악보 미가림·머리 높이 그대로 %d화면 ' % total + tag,
              not bad['sound'] and not bad['solo'],
              str((bad['sound'][:2], bad['solo'][:2])))
        check('JS 오류 ' + tag, not errs, str(errs[:2]))
        if sample:
            print('       · %s — 머리 %s → %s, 악보칸 %s → %s, 배지 %s (단추 %s), %.1fpx "%s"'
                  % (tag, sample['head'][0], sample['head'][1], sample['score'][0], sample['score'][1],
                     sample['chip'], sample['btn'], sample['fs'], sample['text']))
        ctx.close()

    # ── ② 빠르기 표시 = 고른 빠르기 ──
    ctx = b.new_context(viewport={'width': 360, 'height': 740}, locale='ko-KR')
    page = ctx.new_page()
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(300)
    page.click('#coverStart')
    page.wait_for_timeout(300)
    for bpm in (72, 60, 72):
        page.click('button[data-bpm="%d"]' % bpm)
        page.wait_for_timeout(150)
        got = page.evaluate("() => [document.getElementById('tempoLbl').textContent.trim(), document.querySelector('#bpmSeg button.on').getAttribute('data-bpm'), window.__rb.state.bpm]")
        check('♩%d 단추 → 머리 표시 "%s"' % (bpm, got[0]), got[0] == '♩ = %d' % bpm and str(got[1]) == str(bpm) and got[2] == bpm, str(got))
    # 재생 중에도 배지가 악보를 안 가리는지 (실제 재생 흐름)
    page.click('button[data-bpm="60"]')
    page.click('#repBtn')          # 같이
    page.click('#playBtn')
    page.wait_for_timeout(900)
    r = page.evaluate("""() => {
        const chip = document.getElementById('cycleBadge'), sw = document.getElementById('scoreWrap');
        if (chip.hidden) return {hidden: true};
        const c = chip.getBoundingClientRect();
        const hit = [...sw.querySelectorAll('svg.sys')].some(s => {
          const r = s.getBoundingClientRect(), pr = sw.getBoundingClientRect();
          const top = Math.max(r.top, pr.top), bot = Math.min(r.bottom, pr.bottom);
          if (bot <= top) return false;
          return !(c.right <= r.left + 1 || c.left >= r.right - 1 || c.bottom <= top + 1 || c.top >= bot - 1);
        });
        return {hidden: false, hit: hit, text: chip.innerText.trim(), mode: window.__rb.state.repeat};
    }""")
    check('재생 중 배지 보이고 악보와 안 겹침', (not r['hidden']) and (not r['hit']), str(r))
    print('       · 재생 중 배지: %s' % r)
    page.click('#playBtn')
    page.wait_for_timeout(200)
    ctx.close()
    b.close()

print()
print('실패 %d건' % len(fails))
sys.exit(1 if fails else 0)
