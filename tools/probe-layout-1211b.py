#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""세로/가로 레이아웃 정밀 재기 — 응용 연주곡 카드 머리·악보 칸·단계 탭·하단 단추 겹침

  python3 tools/probe-layout-1211b.py [url]
"""
import os, sys, json
from playwright.sync_api import sync_playwright

CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/index.html'

ZOOM = """(z)=>{const l=[];document.querySelectorAll('#practice *').forEach(el=>{
  if(el.ownerSVGElement) return;
  const fs=parseFloat(getComputedStyle(el).fontSize);
  const pf=el.parentElement?parseFloat(getComputedStyle(el.parentElement).fontSize):fs;
  if(fs&&Math.abs(fs-pf)>0.05) l.push([el,fs]);});
  l.forEach(([el,fs])=>{el.style.fontSize=(fs*z).toFixed(1)+'px';});}"""

MEASURE = r"""
() => {
  const R = el => el.getBoundingClientRect();
  const q = s => document.querySelector(s);
  const out = {};
  const card = q('#card'), cr = R(card);
  out.card = {t: Math.round(cr.top), b: Math.round(cr.bottom), h: Math.round(cr.height),
              sh: card.scrollHeight, ch: card.clientHeight};
  const ex = q('#exNo');
  const exr = R(ex);
  const fs = parseFloat(getComputedStyle(ex).fontSize) || 11;
  /* 줄 수 — 글자 범위 사각형의 윗변 */
  const rng = document.createRange(); rng.selectNodeContents(ex);
  const tops = [...rng.getClientRects()].filter(r => r.width > 0.5).map(r => r.top).sort((a,b)=>a-b);
  let lines = 0, prev = -9999;
  tops.forEach(y => { if (y - prev > fs * 0.55) { lines++; prev = y; } });
  out.exNo = {text: ex.textContent, lines: lines, h: Math.round(exr.height), w: Math.round(exr.width),
              fs: fs, top: Math.round(exr.top), bottom: Math.round(exr.bottom),
              sw: ex.scrollWidth, cw: ex.clientWidth};
  /* 카드 안 요소가 카드 아래로/밖으로 넘치는지 */
  out.spill = [];
  document.querySelectorAll('#card > *').forEach(el => {
    const r = R(el);
    if (!r.width || !r.height) return;
    if (el.id === 'scoreWrap') return;
    if (r.bottom > cr.bottom + 1)
      out.spill.push([el.id || el.className.baseVal || el.className || el.tagName,
                      Math.round(r.top), Math.round(r.bottom), Math.round(cr.bottom)]);
  });
  /* 하단 단추와 조작 줄이 겹치는지 (카드 밖으로 나간 ctrl 포함) */
  const ctr = q('.controls'), pager = q('.pager'), pr = R(pager), ctl = R(ctr);
  out.ctrl = {t: Math.round(ctl.top), b: Math.round(ctl.bottom), h: Math.round(ctl.height)};
  out.pager = {t: Math.round(pr.top), b: Math.round(pr.bottom)};
  out.overlapPager = Math.round(ctl.bottom - pr.top);
  /* 악보 칸 */
  const sw = q('#scoreWrap'), swr = R(sw);
  out.scoreWrap = {w: Math.round(swr.width), h: Math.round(swr.height),
                   sh: sw.scrollHeight, ch: sw.clientHeight, sl: sw.scrollLeft, swd: sw.scrollWidth, cw: sw.clientWidth};
  /* svg 가로 채움 비율 */
  const svgs = [...sw.querySelectorAll('svg.sys')].map(s => {
    const r = R(s); return {w: Math.round(r.width), h: Math.round(r.height),
                            fill: +(r.width / swr.width).toFixed(3)};
  });
  out.svgs = svgs;
  /* '밀어 보세요' 배지가 악보·글자를 가리는지 */
  const more = q('.score-more');
  if (more) {
    const mr = R(more);
    out.more = {t: Math.round(mr.top), b: Math.round(mr.bottom), l: Math.round(mr.left), r: Math.round(mr.right)};
    out.moreHits = [];
    sw.querySelectorAll('svg.sys .bnum, svg.sys .lyr').forEach(t => {
      const r = R(t);
      if (r.width < 1 || r.height < 1) return;
      if (r.left < mr.right && r.right > mr.left && r.top < mr.bottom && r.bottom > mr.top)
        out.moreHits.push([t.getAttribute('class'), t.textContent,
                           Math.round(r.left), Math.round(r.top)]);
    });
    out.moreOnScore = sw.querySelectorAll('svg.sys').length ?
      [...sw.querySelectorAll('svg.sys')].some(s => {
        const r = R(s);
        return r.left < mr.right && r.right > mr.left && r.top < mr.bottom && r.bottom > mr.top;
      }) : false;
  }
  /* 단계 탭 — 하나라도 잘리거나 스크롤이 필요한지 */
  const st = q('#stages'), stx = R(st);
  out.stages = {w: Math.round(stx.width), sw: st.scrollWidth, cw: st.clientWidth,
                over: st.scrollWidth - st.clientWidth, btns: []};
  [...st.querySelectorAll('button')].forEach(b => {
    const r = R(b);
    out.stages.btns.push({txt: b.innerText.trim(), l: Math.round(r.left), r: Math.round(r.right),
                          cut: r.right > stx.right + 1 || r.left < stx.left - 1});
  });
  out.stages.cut = out.stages.btns.filter(b => b.cut).map(b => b.txt);
  /* 위쪽 바·아래 바가 화면 안인지 */
  out.vp = {w: innerWidth, h: innerHeight};
  return out;
}
"""


def lesson_page(pg, title):
    return pg.evaluate("""(t)=>{const P=window.__rb.pages;let i=-1;
      P.forEach((p,k)=>{if(p.lesson.no===9 && p.item.title.indexOf(t)>=0 && p.item.no && p.item.no.indexOf('응용')>=0 && i<0)i=k;});
      if(i<0)P.forEach((p,k)=>{if(p.item.title.indexOf(t)>=0)i=k;});return i;}""", title)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    for (W, H, z, tag) in [(360, 740, 1.45, '세로-글자1.45'), (360, 740, 1.0, '세로-보통'),
                           (760, 360, 1.45, '가로-글자1.45'), (760, 360, 1.0, '가로-보통')]:
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(400)
        pg.click('#coverStart')
        pg.wait_for_timeout(300)
        idx = lesson_page(pg, '환희의 송가')
        pg.evaluate('n=>window.__rb.go(n)', idx)
        pg.wait_for_timeout(200)
        if z != 1.0:
            pg.evaluate(ZOOM, z)
            pg.wait_for_timeout(150)
            pg.evaluate("()=>window.dispatchEvent(new Event('resize'))")
            pg.wait_for_timeout(400)
        m = pg.evaluate(MEASURE)
        print('===', tag, 'page', idx, pg.evaluate('window.__rb.cur().lesson.no'),
              pg.evaluate('window.__rb.cur().item.title'))
        print(json.dumps(m, ensure_ascii=False, indent=1))
        print('errors', errs)
        pg.close()
    b.close()
