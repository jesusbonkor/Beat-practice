#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""박자에 원수갚기 1과 — 레이아웃·기능 검수 (Playwright)
320/360/390px × 보통/125% 글꼴에서 표지·연습 8화면·읽는 법·완료 화면을 돌며
넘침/잘림/JS 오류/스크롤을 확인하고, 체크 저장·단계 이동을 검사한다.
"""
import os, sys, json
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://127.0.0.1:8821/index.html")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
os.makedirs(OUT, exist_ok=True)
CHROME = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"

SIZES = [(320, 640), (360, 760), (390, 844)]
SCALES = [(1.0, "n"), (1.25, "f125")]

OVERFLOW_JS = r"""
() => {
  const bad = [];
  const vw = document.documentElement.clientWidth;
  document.querySelectorAll('body *').forEach(el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') return;
    if (el.closest('[hidden]') || el.closest('.sheet-body')) return;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return;
    if (r.right > vw + 1 || r.left < -1) {
      bad.push({tag: el.tagName, cls: (el.className||'').toString().slice(0,50),
                txt: (el.textContent||'').trim().slice(0,30),
                left: Math.round(r.left), right: Math.round(r.right), vw});
    }
  });
  return {scrollW: document.documentElement.scrollWidth, vw, bad: bad.slice(0, 12)};
}
"""

# 화면에 반드시 보여야 하는 요소가 뷰포트 안에 있는지 (스크롤 없이)
FIT_JS = r"""
() => {
  const vh = window.innerHeight, vw = document.documentElement.clientWidth;
  const out = {vh, vw, scrollY: window.scrollY,
               docH: document.documentElement.scrollHeight, bodyH: document.body.scrollHeight,
               items: []};
  const sels = ['.topbar', '.stages', '.card-head', '.checks', '.status', '.score-wrap',
                '#lamps', '.controls', '.play-btn', '.pager', '.ex-tip:not([hidden])'];
  for (const sel of sels) {
    document.querySelectorAll(sel).forEach(el => {
      if (el.closest('[hidden]')) return;
      const cs = getComputedStyle(el);
      if (cs.display === 'none') return;
      const r = el.getBoundingClientRect();
      out.items.push({sel, top: Math.round(r.top), bottom: Math.round(r.bottom),
                      h: Math.round(r.height), visible: r.width > 0 && r.height > 0});
    });
  }
  // 화면 아래로 넘친 요소
  const sc = document.querySelector('.score-wrap');
  if (sc) {
    const svg = sc.querySelector('svg');
    out.score = {h: Math.round(sc.getBoundingClientRect().height),
                 svgH: svg ? Math.round(svg.getBoundingClientRect().height) : 0,
                 svgW: svg ? Math.round(svg.getBoundingClientRect().width) : 0};
  }
  out.below = out.items.filter(i => i.bottom > vh + 1).map(i => i.sel + '@' + i.bottom);
  out.zero = out.items.filter(i => !i.visible || i.h <= 0).map(i => i.sel);
  return out;
}
"""

CLIP_JS = r"""
() => {
  const bad = [];
  document.querySelectorAll('h1,h2,p,li,span,b,em,button,.ex-title,.ex-guide,.status,.ex-tip,.dn-list li,.done-line,.cover-sub').forEach(el => {
    if (el.closest('[hidden]') || el.closest('.sheet-body')) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    if (el.scrollWidth > el.clientWidth + 1) {
      bad.push({cls:(el.className||'').toString().slice(0,40), txt:(el.textContent||'').trim().slice(0,30),
                sw: el.scrollWidth, cw: el.clientWidth});
    }
  });
  return bad.slice(0, 12);
}
"""

errors = []
results = []
fails = []

def attach(page, tag):
    page.on("pageerror", lambda e: errors.append(f"{tag}: pageerror {e}"))
    page.on("console", lambda m: errors.append(f"{tag}: console.{m.type} {m.text}") if m.type == "error" else None)

def check_fit(page, tag):
    ov = page.evaluate(OVERFLOW_JS)
    fit = page.evaluate(FIT_JS)
    clip = page.evaluate(CLIP_JS)
    rec = {"tag": tag, "widths": ov, "fit": fit, "clip": clip}
    results.append(rec)
    ok = True
    if ov["bad"]:
        ok = False
        fails.append(f"{tag}: 가로 넘침 {ov['bad'][:2]}")
    if fit["below"]:
        ok = False
        fails.append(f"{tag}: 화면 아래로 넘침 {fit['below']}")
    if fit["zero"]:
        ok = False
        fails.append(f"{tag}: 높이 0 요소 {fit['zero']}")
    if fit["scrollY"] != 0:
        ok = False
        fails.append(f"{tag}: 스크롤됨 {fit['scrollY']}")
    sc = fit.get("score")
    if sc and sc["svgH"] < 110 and sc["svgW"] > 0:
        ok = False
        fails.append(f"{tag}: 악보가 너무 작음 {fit['score']}")
    if clip:
        ok = False
        fails.append(f"{tag}: 글자 잘림 {clip[:2]}")
    return ok

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME,
                                    args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        for (w, h) in SIZES:
            for scale, sname in SCALES:
                tag = f"{w}-{sname}"
                print(f"== {tag} ==")
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
                page = ctx.new_page()
                attach(page, tag)
                page.goto(BASE, wait_until="networkidle")
                if scale != 1.0:
                    page.add_style_tag(content="html{font-size:125% !important}")
                page.wait_for_timeout(250)

                if not check_fit(page, f"{tag} cover"):
                    pass
                page.screenshot(path=f"{OUT}/{tag}-cover.png")

                # 악기 선택 (표지) — 4종 · 기본 알토
                inst0 = page.evaluate("""() => ({
                  btns: [...document.querySelectorAll('#coverInst button')].map(b => b.textContent.trim()),
                  on: [...document.querySelectorAll('#coverInst button.on')].map(b => b.getAttribute('data-inst')),
                  chip: document.querySelector('#instChipTxt').textContent.trim(),
                  tr: window.__rb.trans()
                })""")
                if inst0["btns"] != ["소프라노", "알토", "테너", "바리톤"]:
                    fails.append(f"{tag} 표지 악기 버튼 {inst0['btns']}")
                if inst0["on"] != ["alto"] or inst0["tr"] != 9 or inst0["chip"] != "알토 E♭":
                    fails.append(f"{tag} 기본 악기 {inst0}")
                page.click('#coverInst button[data-inst="baritone"]')
                page.wait_for_timeout(140)
                inst1 = page.evaluate("""() => ({
                  on: [...document.querySelectorAll('#coverInst button.on')].map(b => b.getAttribute('data-inst')),
                  chip: document.querySelector('#instChipTxt').textContent.trim(),
                  inst: window.__rb.state.inst, tr: window.__rb.trans()})""")
                if inst1["on"] != ["baritone"] or inst1["inst"] != "baritone" or inst1["tr"] != 21 or inst1["chip"] != "바리톤 E♭":
                    fails.append(f"{tag} 악기 선택 {inst1}")

                page.click("#coverStart")
                page.wait_for_timeout(250)
                for i in range(8):
                    page.evaluate("(i) => window.__rb.go(i)", i)
                    page.wait_for_timeout(180)
                    check_fit(page, f"{tag} ex{i}")
                    if w == 360 and scale == 1.0:
                        page.screenshot(path=f"{OUT}/{tag}-ex{i}.png")

                # 본 화면 악기 칩 → 고르기 시트
                page.click("#instChip")
                page.wait_for_timeout(260)
                isheet = page.evaluate("""() => {
                  const p = document.querySelector('#instSheet .sheet-panel');
                  const r = p.getBoundingClientRect();
                  return {bottom: Math.round(r.bottom), vh: window.innerHeight,
                          opts: [...document.querySelectorAll('#instList button')].map(b => b.getAttribute('data-inst')),
                          on: [...document.querySelectorAll('#instList button[aria-pressed="true"]')].map(b => b.getAttribute('data-inst'))};
                }""")
                if isheet["bottom"] > isheet["vh"] + 1:
                    fails.append(f"{tag} 악기 시트가 화면 밖 {isheet}")
                if isheet["opts"] != ["soprano", "alto", "tenor", "baritone"] or isheet["on"] != ["baritone"]:
                    fails.append(f"{tag} 악기 시트 목록 {isheet}")
                page.screenshot(path=f"{OUT}/{tag}-inst.png")
                page.click('#instList button[data-inst="soprano"]')
                page.wait_for_timeout(150)
                page.click("#instOk")
                page.wait_for_timeout(160)
                chip2 = page.evaluate("""() => ({chip: document.querySelector('#instChipTxt').textContent.trim(),
                    inst: window.__rb.state.inst, hidden: document.querySelector('#instSheet').hidden})""")
                if chip2["chip"] != "소프라노 B♭" or chip2["inst"] != "soprano" or not chip2["hidden"]:
                    fails.append(f"{tag} 악기 칩 변경 {chip2}")

                # 반복·교대 — 끔 → 같이 → 교대 3단계 순환과 배지
                page.evaluate("() => window.__rb.go(0)")
                page.wait_for_timeout(200)
                page.click("#repBtn")
                page.wait_for_timeout(90)
                m1 = page.evaluate("() => window.__rb.state.repeat")
                page.click("#repBtn")
                page.wait_for_timeout(90)
                m2 = page.evaluate("""() => ({mode: window.__rb.state.repeat,
                    lbl: document.querySelector('#repLbl').textContent.trim(),
                    ico: document.querySelector('#repIco').textContent.trim(),
                    dm: document.querySelector('#repBtn').getAttribute('data-mode')})""")
                if m1 != "together" or m2["mode"] != "alternate" or m2["lbl"] != "교대" or m2["dm"] != "alternate":
                    fails.append(f"{tag} 반복 3단계 {m1} {m2}")
                page.click("#playBtn")
                page.wait_for_timeout(900)
                bg = page.evaluate("""() => { const b = document.querySelector('#cycleBadge');
                    const r = b.getBoundingClientRect(), s = document.querySelector('.score-wrap').getBoundingClientRect();
                    return {hidden: b.hidden, txt: b.textContent.trim(),
                            left: Math.round(r.left), right: Math.round(r.right),
                            sl: Math.round(s.left), sr: Math.round(s.right)}; }""")
                if bg["hidden"] or not bg["txt"] or bg["left"] < bg["sl"] - 1 or bg["right"] > bg["sr"] + 1:
                    fails.append(f"{tag} 교대 배지 {bg}")
                solo_fit = page.evaluate("""() => { const b = document.querySelector('#cycleBadge');
                    const old = b.textContent, oc = b.className;
                    b.hidden = false; b.className = 'cycle-badge solo'; b.textContent = '🥁 메트로놈만 · 혼자 불어 보기';
                    const r = b.getBoundingClientRect(), s = document.querySelector('.score-wrap').getBoundingClientRect();
                    const out = {left: Math.round(r.left), right: Math.round(r.right), sl: Math.round(s.left), sr: Math.round(s.right)};
                    b.textContent = old; b.className = oc; return out; }""")
                if solo_fit["left"] < solo_fit["sl"] - 1 or solo_fit["right"] > solo_fit["sr"] + 1:
                    fails.append(f"{tag} 혼자 배지 폭 넓이 초과 {solo_fit}")
                page.screenshot(path=f"{OUT}/{tag}-alt.png")
                page.click("#playBtn")
                page.wait_for_timeout(220)
                page.click("#repBtn")
                page.wait_for_timeout(90)

                # 읽는 법
                page.click("#openGuide")
                page.wait_for_timeout(250)
                gfit = page.evaluate("""() => {
                  const p = document.querySelector('.sheet-panel');
                  const r = p.getBoundingClientRect();
                  const b = document.querySelector('.sheet-body');
                  return {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height),
                          vh: window.innerHeight, scrollable: b.scrollHeight > b.clientHeight + 1,
                          btn: Math.round(document.querySelector('.sheet-ok').getBoundingClientRect().bottom)};
                }""")
                if gfit["bottom"] > gfit["vh"] + 1 or gfit["btn"] > gfit["vh"] + 1:
                    fails.append(f"{tag} guide: 패널이 화면 밖 {gfit}")
                page.screenshot(path=f"{OUT}/{tag}-guide.png")
                page.click("#sheetOk")
                page.wait_for_timeout(150)

                # 체크 저장
                page.evaluate("() => window.__rb.go(2)")
                page.wait_for_timeout(150)
                page.click('.checks button[data-check="clap"]')
                page.click('.checks button[data-check="sax"]')
                page.wait_for_timeout(120)
                page.reload(wait_until="networkidle")
                if scale != 1.0:
                    page.add_style_tag(content="html{font-size:125% !important}")
                page.wait_for_timeout(200)
                page.click("#coverStart")
                page.wait_for_timeout(280)
                st = page.evaluate("""() => ({
                  pos: window.__rb.state.pos,
                  checks: window.__rb.state.checks['e21'] || null,
                  pressed: [...document.querySelectorAll('.checks button')].map(b => b.getAttribute('aria-pressed')),
                  bpm: window.__rb.state.bpm, metro: window.__rb.state.metro,
                  inst: window.__rb.state.inst
                })""")
                if not (st["checks"] and st["checks"].get("clap") and st["checks"].get("sax")):
                    fails.append(f"{tag} 체크 저장 실패 {st['checks']}")
                if st["pos"] != 2:
                    fails.append(f"{tag} 위치 복원 실패 pos={st['pos']}")
                if st["pressed"] != ["true", "false", "true"]:
                    fails.append(f"{tag} 체크 표시 {st['pressed']}")
                if st["inst"] != "soprano":
                    fails.append(f"{tag} 악기 저장 실패 inst={st['inst']}")

                # 빨라기·메트로놈 설정 저장
                page.evaluate("() => window.__rb.go(0)")
                page.click('.seg button[data-bpm="72"]')
                page.click("#metroBtn")
                page.click("#repBtn")
                page.wait_for_timeout(140)
                page.reload(wait_until="networkidle")
                page.wait_for_timeout(200)
                page.click("#coverStart")
                page.wait_for_timeout(200)
                st2 = page.evaluate("""() => ({
                  bpm: window.__rb.state.bpm,
                  metro: window.__rb.state.metro,
                  repeat: window.__rb.state.repeat,
                  segOn: document.querySelector('.seg button.on').getAttribute('data-bpm'),
                  metroPressed: document.querySelector('#metroBtn').getAttribute('aria-pressed'),
                  repPressed: document.querySelector('#repBtn').getAttribute('aria-pressed'),
                  repLabel: document.querySelector('#repBtn .rl').textContent.trim()
                })""")
                if st2["bpm"] != 72 or st2["metro"] is not False or st2["segOn"] != "72":
                    fails.append(f"{tag} 설정 저장 실패 {st2}")
                if st2["repeat"] != "together" or st2["repPressed"] != "true" or st2["repLabel"] != "같이":
                    fails.append(f"{tag} 반복 설정 저장 실패 {st2}")

                # 단계 이동
                page.click('.stages button[data-stage="2"]')
                page.wait_for_timeout(200)
                pos = page.evaluate("() => window.__rb.state.pos")
                if pos != 5:
                    fails.append(f"{tag} 단계 이동 실패 pos={pos}")

                ctx.close()
        browser.close()

    print(json.dumps({"checks": len(results), "fails": fails, "errors": errors[:10]},
                     ensure_ascii=False, indent=1))
    print("RESULT:", "PASS" if not fails and not errors else "FAIL")

run()
