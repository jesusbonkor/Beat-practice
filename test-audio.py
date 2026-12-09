#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""박자에 원수갚기 1과 — 소리·박자 검증 (Playwright + WebAudio 분석)
1) 표지 버튼에서 오디오 잠금이 풀리는지 (autoplay 허용 플래그 없이, 실제 클릭으로)
2) 4박 예비 카운트 4클릭 + 연습 박이 정확히 step 간격인지
3) 음표는 소리, 쉼표는 무음인지 (RMS)
4) 하이라이트(.beat.on)가 스케줄과 같은 박자에 켜지는지
5) ♩=60 → 72 전환, 메트로놈 토글, 멈춤 동작
6) 🔁 반복(같이) — 한 바퀴 뒤 끊기지 않고 다음 바퀴로 이어지는지, 끄면 1회 후 멈추는지
7) 🔁 교대 — 홀수 바퀴 소리+박자 / 짜수 바퀴 메트로놈만(클릭은 강제로 울림), 바퀴별 배지
8) 악기 4종(소프라노·알토·테너·바리톤) 실음 이조와 스펙트럼 피크, 바리톤 저음역 들림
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
  const an2 = A.ctx.createAnalyser();
  an2.fftSize = 16384;
  an2.smoothingTimeConstant = 0.35;
  A.master.connect(an2);
  window.__an2 = an2;
  window.__rms = () => {
    const b = new Float32Array(an.fftSize);
    an.getFloatTimeDomainData(b);
    let s = 0; for (let i = 0; i < b.length; i++) s += b[i] * b[i];
    return Math.sqrt(s / b.length);
  };
  return A.ctx.state;
}
"""

SPEC = r"""
() => {
  const an = window.__an2, f = new Float32Array(an.frequencyBinCount);
  an.getFloatFrequencyData(f);
  const sr = an.context.sampleRate, n = an.fftSize;
  let best = [0, -999], low = [0, -999];
  for (let i = 1; i < f.length; i++) {
    const hz = i * sr / n;
    if (hz > 5000) break;
    if (f[i] > best[1]) best = [hz, f[i]];
    if (hz < 400 && f[i] > low[1]) low = [hz, f[i]];
  }
  return {bestHz: best[0], bestDb: best[1], lowHz: low[0], lowDb: low[1]};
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

SAMPLE_ALT = r"""
async (ms) => {
  const out = [];
  const t0 = performance.now();
  while (performance.now() - t0 < ms) {
    const b = document.querySelector('#cycleBadge');
    out.push([window.__rb.A.ctx.currentTime, window.__rms(),
              (document.querySelector('.beat.on') || {}).dataset ?
                (document.querySelector('.beat.on').dataset.i) : null,
              b && !b.hidden ? b.textContent.trim() : null]);
    await new Promise(r => setTimeout(r, 20));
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

        # 7) 🔁 반복 — 한 바퀴(8박)가 끝나도 끊기지 않고 다음 바퀴로 이어지는지
        page.evaluate("() => { window.__rb.stop(); window.__rb.setInst('alto'); window.__rb.go(1); }")
        page.wait_for_timeout(220)
        page.click("#repBtn")
        page.wait_for_timeout(80)
        rp = page.evaluate("""() => ({repeat: window.__rb.state.repeat,
            pressed: document.querySelector('#repBtn').getAttribute('aria-pressed'),
            mode: document.querySelector('#repBtn').getAttribute('data-mode'),
            lbl: document.querySelector('#repLbl').textContent.trim()})""")
        check("repeat-ui", rp["repeat"] == "together" and rp["pressed"] == "true"
              and rp["mode"] == "together" and rp["lbl"] == "같이", f"반복(같이) 토글 {rp}")
        page.click("#playBtn")
        page.wait_for_timeout(120)
        badge1 = page.evaluate("""() => { const b = document.querySelector('#cycleBadge');
            return {hidden: b.hidden, txt: b.textContent.trim(), cls: b.className}; }""")
        check("repeat-badge", (not badge1["hidden"]) and badge1["txt"] == "🎵 소리 + 박자",
              f"반복 배지 {badge1}")
        sch3 = page.evaluate("() => ({step: window.__rb.A.step, t0: window.__rb.A.t0})")
        samples3 = page.evaluate(SAMPLE, 18000)
        step3 = sch3["step"]
        t03 = sch3["t0"]

        def gidx(t):
            return int((t - t03) / step3) - 4

        def peaks_from(samples, start_beat, n):
            out = []
            for k in range(n):
                s = t03 + (4 + start_beat + k) * step3
                vals = [val for (t, val, _) in samples if s + 0.03 <= t <= s + 0.7 * step3]
                out.append(max(vals) if vals else 0.0)
            return out

        maxg = max(gidx(t) for (t, v, di) in samples3)
        check("repeat-continues", maxg >= 12, f"예비 4박 뒤 최대 박 위치 g={maxg} (둘째 바퀴까지 진행)")
        pk3 = peaks_from(samples3, 0, 16)
        pat3 = ["n", "n", "n", "r"] * 2  # 연습 1-2: 두 마디 모두 넷째 박 쉼
        loud2 = [pk3[i] for i in range(8, 16) if pat3[i % 4] == "n"]
        soft2 = [pk3[i] for i in range(8, 16) if pat3[i % 4] == "r"]
        check("repeat-second-cycle-sound", min(loud2) > 0.01,
              f"둘째 바퀴 음표 피크={[round(x, 4) for x in loud2]}")
        check("repeat-second-cycle-rests", max(soft2) < min(loud2) * 0.35,
              f"둘째 바퀴 쉼표 피크={[round(x, 4) for x in soft2]}")

        miss3, checked3 = 0, 0
        for (t, v, di) in samples3:
            g = gidx(t)
            if g < 0:
                continue
            checked3 += 1
            if di is None or abs(int(di) - (g % 8)) > 0:
                miss3 += 1
        check("repeat-highlight", checked3 > 300 and miss3 <= max(8, checked3 * 0.03),
              f"반복 중 하이라이트 검사 {checked3}건 · 불일치 {miss3}건")
        live = page.evaluate("""() => ({playing: window.__rb.A.playing,
            sched: window.__rb.A.sched.length, cycles: window.__rb.A.cycles})""")
        check("repeat-no-stop", live["playing"] and live["sched"] > 24 and live["cycles"] >= 2,
              f"반복 중 상태 {live}")

        # 반복을 끄면 한 번만 재생하고 멈춰야 한다 (같이 → 교대 → 끔)
        page.click("#playBtn")
        page.wait_for_timeout(120)
        page.click("#repBtn")
        page.wait_for_timeout(60)
        page.click("#repBtn")
        page.wait_for_timeout(80)
        offm = page.evaluate("""() => ({repeat: window.__rb.state.repeat,
            hidden: document.querySelector('#cycleBadge').hidden,
            lbl: document.querySelector('#repLbl').textContent.trim()})""")
        check("repeat-off-state", offm["repeat"] == "off" and offm["lbl"] == "반복" and offm["hidden"],
              f"반복 끔 상태 {offm}")
        page.click("#playBtn")
        page.wait_for_timeout(int((4 + 8) * step3 * 1000) + 900)
        fin2 = page.evaluate("""() => ({playing: window.__rb.A.playing,
            repeat: window.__rb.state.repeat, cycles: window.__rb.A.cycles,
            on: document.querySelectorAll('.beat.on').length})""")
        check("repeat-off-stops", (not fin2["playing"]) and fin2["repeat"] == "off" and fin2["on"] == 0,
              f"반복 끔 뒤 {fin2}")

        # 7-b) 🔁 교대 — 홀수 바퀴 소리+박자, 짜수 바퀴는 메트로놈만(혼자 부는 차례)
        page.evaluate("() => { window.__rb.stop(); window.__rb.go(1); }")
        page.wait_for_timeout(200)
        page.click("#repBtn")
        page.wait_for_timeout(60)
        page.click("#repBtn")
        page.wait_for_timeout(80)
        alt0 = page.evaluate("""() => ({repeat: window.__rb.state.repeat,
            lbl: document.querySelector('#repLbl').textContent.trim(),
            mode: document.querySelector('#repBtn').getAttribute('data-mode'),
            metro: window.__rb.state.metro})""")
        check("alternate-ui", alt0["repeat"] == "alternate" and alt0["lbl"] == "교대"
              and alt0["mode"] == "alternate", f"교대 선택 {alt0}")
        page.click("#playBtn")
        page.wait_for_timeout(120)
        sch4 = page.evaluate("() => ({step: window.__rb.A.step, t0: window.__rb.A.t0})")
        samples4 = page.evaluate(SAMPLE_ALT, 18000)
        step4 = sch4["step"]
        t04 = sch4["t0"]

        def g4(t):
            return int((t - t04) / step4) - 4

        def wins(samples, start_beat, n, off, frac):
            out = []
            for k in range(n):
                s = t04 + (4 + start_beat + k) * step4
                vals = [val for (t, val, _, _) in samples if s + off <= t <= s + frac * step4]
                out.append(max(vals) if vals else 0.0)
            return out

        pat4 = ["n", "n", "n", "r"] * 2
        sus1 = wins(samples4, 0, 8, 0.25, 0.75)   # 1바퀴: 소리 지속 구간
        sus2 = wins(samples4, 8, 8, 0.25, 0.75)   # 2바퀴: 같은 자리, 소리 없어야 함
        onset2 = wins(samples4, 8, 8, 0.005, 0.14)  # 2바퀴: 메트로놈 클릭
        n1 = [sus1[i] for i in range(8) if pat4[i % 4] == "n"]
        check("alternate-cycle1-sound", min(n1) > 0.02, f"1바퀴 음표 지속 RMS={[round(x, 4) for x in n1]}")
        check("alternate-cycle2-metronome-only", max(sus2) < 0.006,
              f"2바퀴 같은 자리 RMS={[round(x, 4) for x in sus2]} (악기 소리 없음)")
        check("alternate-cycle2-clicks", min(onset2) > 0.004,
              f"2바퀴 박 앞 클릭 피크={[round(x, 4) for x in onset2]}")

        from collections import Counter
        c1 = Counter(txt for (t, v, di, txt) in samples4 if 0 <= g4(t) < 8 and txt)
        c2 = Counter(txt for (t, v, di, txt) in samples4 if 8 <= g4(t) < 16 and txt)
        top1 = c1.most_common(1)[0] if c1 else (None, 0)
        top2 = c2.most_common(1)[0] if c2 else (None, 0)
        check("alternate-badge", top1[0] == "🎵 소리 + 박자"
              and top2[0] == "🥁 메트로놈만 · 혼자 불어 보기"
              and top1[1] > c1.total() * 0.9 and top2[1] > c2.total() * 0.9,
              f"바퀴별 배지 1={dict(c1)} 2={dict(c2)}")
        hl_miss, hl_n = 0, 0
        for (t, v, di, txt) in samples4:
            g = g4(t)
            if not (8 <= g < 16):
                continue
            hl_n += 1
            if di is None or int(di) != g % 8:
                hl_miss += 1
        check("alternate-cycle2-highlight", hl_n > 100 and hl_miss <= max(5, hl_n * 0.04),
              f"2바퀴 하이라이트 {hl_n}건 · 불일치 {hl_miss}건")
        page.evaluate("() => window.__rb.stop()")
        page.wait_for_timeout(80)

        # 8) 악기별 실음(콘서트 피치) — 기보는 그대로, 소리만 이조
        EXPECT = [("soprano", 2, 65), ("alto", 9, 58), ("tenor", 14, 53), ("baritone", 21, 46)]
        page.evaluate("() => { window.__rb.stop(); window.__rb.go(0); }")
        page.wait_for_timeout(150)
        for (iid, tr, midi) in EXPECT:
            page.evaluate("(id) => { window.__rb.stop(); window.__rb.setInst(id); }", iid)
            page.wait_for_timeout(100)
            page.click("#playBtn")
            page.wait_for_timeout(60)
            info = page.evaluate("""() => { const A = window.__rb.A;
                const e = A.sched.find(x => x.i === 0);
                return {m: e.m, tr: window.__rb.trans(), inst: window.__rb.state.inst, step: A.step}; }""")
            check(f"inst-{iid}-pitch", info["m"] == midi and info["tr"] == tr,
                  f"{iid}: 기보 솔(67) → 실음 midi {info['m']} (기대 {midi}, 이조 -{tr})")
            wait_ms = int((0.22 + 4 * info["step"] + 0.32) * 1000) - 60
            page.wait_for_timeout(max(200, wait_ms))
            spec = page.evaluate(SPEC)
            f0 = 440.0 * 2 ** ((midi - 69) / 12.0)
            k = round(spec["bestHz"] / f0) if f0 else 0
            near = k >= 1 and abs(spec["bestHz"] - k * f0) <= max(4.0, f0 * 0.03)
            check(f"inst-{iid}-sound", near and spec["bestDb"] > -80,
                  f"{iid}: 실음 {f0:.1f}Hz · 스펙트럼 최강 {spec['bestHz']:.1f}Hz {spec['bestDb']:.1f}dB")
            page.evaluate("() => window.__rb.stop()")
            page.wait_for_timeout(80)

        # 9) 바리톤 저음역 멜로디(기보 도 C4 = 실음 78Hz)도 들리는지
        page.evaluate("() => { window.__rb.stop(); window.__rb.go(5); }")
        page.wait_for_timeout(180)
        page.click("#playBtn")
        page.wait_for_timeout(60)
        low = page.evaluate("""() => { const A = window.__rb.A;
            const e = A.sched.find(x => x.i === 0);
            return {m: e.m, step: A.step}; }""")
        page.wait_for_timeout(max(200, int((0.22 + 4 * low["step"] + 0.32) * 1000) - 60))
        rms_low = page.evaluate("() => window.__rms()")
        spec_low = page.evaluate(SPEC)
        check("baritone-low-melody", low["m"] == 39 and rms_low > 0.006 and spec_low["bestDb"] > -80,
              f"바리톤 기보 도(C4) → 실음 midi {low['m']} (78Hz) RMS={rms_low:.4f} 최강 {spec_low['bestHz']:.1f}Hz")
        page.evaluate("() => window.__rb.stop()")

        check("no-pageerror", not errs, f"JS 오류 {errs[:3]}")

        b.close()

def main():
    run()
    print("\n".join(notes))
    print(json.dumps({"fails": fails}, ensure_ascii=False, indent=1))
    print("RESULT:", "PASS" if not fails else "FAIL")

main()
