#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""박자에 원수갚기 1과 — 소리·박자 검증 (Playwright + WebAudio 분석)
1) 표지 버튼에서 오디오 잠금이 풀리는지 (autoplay 허용 플래그 없이, 실제 클릭으로)
2) 4박 예비 카운트 4클릭 + 연습 박이 정확히 step 간격인지
3) 음표는 소리, 쉼표는 무음인지 (RMS)
4) 하이라이트(.beat.on)가 스케줄과 같은 박자에 켜지는지
5) ♩=60 → 72 전환, 메트로놈 토글, 멈춤 동작
"""
import os, json
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://127.0.0.1:8821/index.html")
CHROME = "/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"

fails, notes = [], []

def check(tag, ok, msg=""):
    notes.append(("OK  " if ok else "!!  ") + f"[{tag}] {msg}")
    if not ok:
        fails.append(f"{tag}: {msg}")

INSTALL = r"""
() => {
  const A = window.__rb.A;
  if (!A.ctx) return 'noctx';
  const an = A.ctx.createAnalyser();
  an.fftSize = 2048;
  A.master.connect(an);
  window.__an = an;
  window.__rms = () => {
    const b = new Float32Array(an.fftSize);
    an.getFloatTimeDomainData(b);
    let s = 0; for (let i = 0; i < b.length; i++) s += b[i] * b[i];
    return Math.sqrt(s / b.length);
  };
  return A.ctx.state;
}
"""

SAMPLE = r"""
async (ms) => {
  const out = [];
  const t0 = performance.now();
  while (performance.now() - t0 < ms) {
    out.push([window.__rb.A.ctx.currentTime, window.__rms(),
              (document.querySelector('.beat.on') || {}).dataset ?
                (document.querySelector('.beat.on').dataset.i) : null]);
    await new Promise(r => setTimeout(r, 10));
  }
  return out;
}
"""

def beat_peaks(samples, t0, step, count_in, nbeats):
    """박마다 최대 RMS"""
    peaks = []
    for i in range(nbeats):
        s = t0 + (count_in + i) * step
        e = s + step * 0.7
        vals = [v for (t, v, _) in samples if s + 0.03 <= t <= e]
        peaks.append(max(vals) if vals else 0.0)
    cin = []
    for k in range(count_in):
        s = t0 + k * step
        vals = [v for (t, v, _) in samples if s + 0.005 <= t <= s + 0.2]
        cin.append(max(vals) if vals else 0.0)
    return peaks, cin

def run():
    with sync_playwright() as p:
        # autoplay 허용 플래그 없이: 실제 클릭 제스처로 잠금이 풀리는지 본다
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 360, "height": 760}, locale="ko-KR")
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until="networkidle")

        # 1) init에서 컨텍스트 생성 → 표지 버튼에서 running
        pre = page.evaluate("() => (window.__rb.A.ctx ? window.__rb.A.ctx.state : 'none')")
        check("audio-create", pre in ("suspended", "running"), f"init 시점 state={pre}")
        page.click("#coverStart")
        page.wait_for_timeout(250)
        st = page.evaluate("() => window.__rb.A.ctx.state")
        check("audio-unlock", st == "running", f"표지 버튼 클릭만으로 state={st}")

        a = page.evaluate(INSTALL)
        check("analyser", a == "running", f"분석기 연결 state={a}")

        # 2) 첫 ▶ — 스케줄 구조 (연습 1-2, ♩=60)
        page.evaluate("() => window.__rb.go(1)")
        page.wait_for_timeout(120)
        page.click("#playBtn")          # 실제 버튼 클릭
        page.wait_for_timeout(80)
        sch = page.evaluate("""() => {
          const A = window.__rb.A;
          return {step: A.step, t0: A.t0, countIn: A.countIn, playing: A.playing,
                  ev: A.sched.map(e => ({i: e.i, t: +(e.t - A.t0).toFixed(4)})),
                  bpm: window.__rb.state.bpm,
                  btn: document.querySelector('#pbTxt').textContent.trim()};
        }""")
        check("play-starts", sch["playing"], f"▶ 클릭 후 playing={sch['playing']}, 버튼={sch['btn']}")
        check("sched-step", abs(sch["step"] - 1.0) < 1e-9, f"♩=60 step={sch['step']}")
        idxs = [e["i"] for e in sch["ev"]]
        check("sched-count", idxs[:4] == [-4, -3, -2, -1], f"예비 4박 {idxs[:4]}")
        check("sched-beats", idxs[4:] == list(range(8)), f"연습 8박 {idxs[4:]}")
        gaps = [round(sch["ev"][k + 1]["t"] - sch["ev"][k]["t"], 4) for k in range(len(sch["ev"]) - 1)]
        check("sched-gaps", all(abs(g - 1.0) < 2e-3 for g in gaps), f"간격={sorted(set(gaps))}")

        # 파형 채취 (12박 ≈ 12.2초)
        samples = page.evaluate(SAMPLE, 12600)
        peaks, cin = beat_peaks(samples, sch["t0"], sch["step"], 4, 8)
        check("countin-clicks", min(cin) > 0.004, f"예비 클릭 피크={[round(x,4) for x in cin]}")
        pattern = ["n", "n", "n", "r", "n", "n", "n", "r"]
        loud = [peaks[i] for i in range(8) if pattern[i] == "n"]
        soft = [peaks[i] for i in range(8) if pattern[i] == "r"]
        check("notes-sound", min(loud) > 0.01, f"음표 피크={[round(x,4) for x in peaks]}")
        # 메트로놈이 켜져 있으므로 쉼표 박에는 '클릭'만 남는다 (음표의 1/3 이하)
        check("rests-no-tone", max(soft) < min(loud) * 0.35,
              f"쉼표 박 피크={[round(x,4) for x in soft]} (음표 최소 {round(min(loud),4)}, 클릭만)")

        # 메트로놈 끄고 다시: 쉼표는 완전 무음이어야 한다
        page.click("#metroBtn")
        page.wait_for_timeout(80)
        page.evaluate("() => window.__rb.go(1)")
        page.wait_for_timeout(150)
        page.click("#playBtn")
        page.wait_for_timeout(60)
        sch_off = page.evaluate("() => ({step: window.__rb.A.step, t0: window.__rb.A.t0})")
        samples_off = page.evaluate(SAMPLE, 12600)
        peaks_off, cin_off = beat_peaks(samples_off, sch_off["t0"], sch_off["step"], 4, 8)
        loud_off = [peaks_off[i] for i in range(8) if pattern[i] == "n"]
        soft_off = [peaks_off[i] for i in range(8) if pattern[i] == "r"]
        check("metrooff-rests-silent", max(soft_off) < 0.0025 and min(loud_off) > 0.01,
              f"메트로놈 끔: 음표 {[round(x,4) for x in loud_off]} / 쉼표 {[round(x,4) for x in soft_off]}")
        check("metrooff-countin", min(cin_off) > 0.004, f"예비 클릭은 유지 {[round(x,4) for x in cin_off]}")
        page.click("#metroBtn")   # 다시 켜기
        page.wait_for_timeout(80)

        # 끝났는지
        fin = page.evaluate("""() => ({playing: window.__rb.A.playing,
            btn: document.querySelector('#pbTxt').textContent.trim(),
            on: document.querySelectorAll('.beat.on').length,
            status: document.querySelector('#statusTxt').textContent.trim()})""")
        check("play-ends", (not fin["playing"]) and fin["on"] == 0, f"종료 상태 {fin}")

        # 3) 하이라이트 동기 (연습 2-1, ♩=72)
        page.evaluate("() => window.__rb.go(2)")
        page.wait_for_timeout(120)
        page.click('.seg button[data-bpm="72"]')
        page.wait_for_timeout(80)
        page.click("#playBtn")
        page.wait_for_timeout(60)
        sch2 = page.evaluate("() => ({step: window.__rb.A.step, t0: window.__rb.A.t0})")
        check("bpm72-step", abs(sch2["step"] - 60 / 72) < 1e-9, f"♩=72 step={sch2['step']:.4f}")
        samples2 = page.evaluate(SAMPLE, 9000)
        # 하이라이트 일치 검사
        mismatch, checked = 0, 0
        for (t, v, di) in samples2:
            rel = t - sch2["t0"]
            exp = int(rel // sch2["step"]) - 4
            if exp < 0 or exp > 7:
                continue
            checked += 1
            if di is None or abs(int(di) - exp) > 1:
                mismatch += 1
        check("highlight-sync", checked > 100 and mismatch <= max(3, checked * 0.02),
              f"검사 {checked}건 · 불일치 {mismatch}건")

        # 4) 멈춤
        page.click("#playBtn")
        page.wait_for_timeout(150)
        stop = page.evaluate("""() => ({playing: window.__rb.A.playing,
            on: document.querySelectorAll('.beat.on').length,
            lamps: document.querySelectorAll('#lamps i.on').length,
            btn: document.querySelector('#pbTxt').textContent.trim(),
            time: window.__rb.A.ctx.currentTime})""")
        check("stop", (not stop["playing"]) and stop["on"] == 0 and stop["lamps"] == 0 and stop["btn"] == "리듬 듣기",
              f"멈춤 후 {stop}")
        page.wait_for_timeout(400)
        rms_after = page.evaluate("() => window.__rms()")
        check("stop-silent", rms_after < 0.004, f"멈춘 뒤 RMS={rms_after:.5f}")

        # 5) 메트로놈 토글
        page.click("#metroBtn")
        page.wait_for_timeout(80)
        m = page.evaluate("""() => ({metro: window.__rb.state.metro,
            pressed: document.querySelector('#metroBtn').getAttribute('aria-pressed')})""")
        check("metro-toggle", m["metro"] is False and m["pressed"] == "false", f"토글 {m}")

        # 6) 응용곡 멜로디 피치 — 스케줄된 음이 악보와 같은지 (음정 계산)
        page.evaluate("() => window.__rb.go(5)")   # 응용 1 작은 별
        page.wait_for_timeout(150)
        pit = page.evaluate("""() => window.__rb.exercises[5].beats.map(b => b.midi)""")
        expect = [60, 60, 67, 67, 69, 69, 67, None, 65, 65, 64, 64, 62, 62, 60, None,
                  67, 67, 65, 65, 64, 64, 62, None, 65, 65, 64, 64, 62, 62, 60, None]
        check("melody-pitches", pit == expect, f"작은 별 32박 midi 일치={pit == expect}")

        check("no-pageerror", not errs, f"JS 오류 {errs[:3]}")

        b.close()

def main():
    run()
    print("\n".join(notes))
    print(json.dumps({"fails": fails}, ensure_ascii=False, indent=1))
    print("RESULT:", "PASS" if not fails else "FAIL")

main()
