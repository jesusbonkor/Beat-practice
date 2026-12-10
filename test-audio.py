#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""소리·박자 검증 (Playwright + WebAudio 분석)

1) 표지를 누르면 오디오 잠금이 풀리는지
2) 4박 예비 카운트 뒤 첫 박이 정확한 간격으로 울리는지
3) 음표는 소리, 쉼표는 무음인지 (박마다 RMS)
4) 악보 하이라이트가 연주를 따라가는지
5) ♩=60 → 72, 멈춤
6) 반복(같이/교대) — 바퀴가 이어지는지, 교대 짝수 바퀴는 소리가 빠지는지
7) 악기 4종 이조 — 실음(콘서트 피치)이 기보보다 낮게 나는지
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')  # 헤드리스 크롬 라이브러리
fails, notes = [], []


def check(tag, ok, msg=''):
    notes.append(('OK  ' if ok else '!!  ') + '[%s] %s' % (tag, msg))
    if not ok:
        fails.append('%s: %s' % (tag, msg))


INSTALL = r"""
() => {
  const A = window.__rb.A;
  if (!A.ctx) return 'noctx';
  const an = A.ctx.createAnalyser(); an.fftSize = 1024;
  A.master.connect(an); window.__an = an;
  const an2 = A.ctx.createAnalyser(); an2.fftSize = 16384; an2.smoothingTimeConstant = 0.3;
  A.master.connect(an2); window.__an2 = an2;
  window.__rms = () => {
    const b = new Float32Array(an.fftSize); an.getFloatTimeDomainData(b);
    let s = 0; for (let i = 0; i < b.length; i++) s += b[i]*b[i];
    return Math.sqrt(s / b.length);
  };
  window.__samples = [];
  window.__sampler = setInterval(() => {
    window.__samples.push([A.ctx.currentTime, window.__rms()]);
  }, 20);
  return A.ctx.state;
}
"""

PEAK = r"""
() => {
  const an = window.__an2, f = new Float32Array(an.frequencyBinCount);
  an.getFloatFrequencyData(f);
  const sr = an.context.sampleRate, n = an.fftSize;
  let best = [0, -999];
  for (let i = 2; i < f.length; i++) {
    const hz = i * sr / n;
    if (hz > 4000) break;
    if (f[i] > best[1]) best = [hz, f[i]];
  }
  return { hz: best[0], db: best[1] };
}
"""


def beat_levels(page, t0, step, n_beats, start_beat=0):
    """예약 시각 기준으로 박마다 RMS 최대값을 계산한다."""
    return page.evaluate("""async (a) => {
      const [t0, step, n, s0] = a;
      const out = [];
      for (let i = 0; i < n; i++) {
        const a0 = t0 + (s0 + i) * step;
        const target = a0 + step * 0.55;
        const wait = (target - window.__rb.A.ctx.currentTime) * 1000;
        if (wait > 0) await new Promise(r => setTimeout(r, wait));
        const t = window.__rb.A.ctx.currentTime;
        let mx = 0;
        window.__samples.forEach(s => {
          if (s[0] >= a0 + step * 0.08 && s[0] <= a0 + step * 0.72) mx = Math.max(mx, s[1]);
        });
        out.push(+mx.toFixed(4));
      }
      return out;
    }""", [t0, step, n_beats, start_beat])


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME,
                          args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 360, 'height': 760}, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(400)

    # 1) 표지에서 오디오 잠금 풀기
    page.click('#coverStart')
    page.wait_for_timeout(300)
    state = page.evaluate(INSTALL)
    check('오디오', state == 'running', 'AudioContext 상태 %s' % state)

    # 2) 1과 연습 1-2 — 1·2·3박 소리, 4박 쉼 (두 마디)
    page.evaluate('window.__rb.go(1)')
    page.wait_for_timeout(200)
    page.evaluate('window.__rb.start()')
    page.wait_for_timeout(150)
    sched = page.evaluate('window.__rb.A.sched.length')
    check('예약', sched > 0, '예약 %d건 (음 + 메트로놈)' % sched)
    t0 = page.evaluate('window.__rb.A.t0')
    step = page.evaluate('window.__rb.A.step')
    # 예비 카운트 4박 뒤부터 8박
    lv = beat_levels(page, t0, step, 8, 4)
    notes_lv = lv[0:3] + lv[4:7]
    rest_lv = [lv[3], lv[7]]
    check('음표 소리', min(notes_lv) > 0.02, '음표 박 RMS %s' % notes_lv)
    check('쉼표 무음', max(rest_lv) < min(notes_lv) * 0.35,
          '쉼표 박 RMS %s (음표 최소 %.3f)' % (rest_lv, min(notes_lv)))

    on = page.evaluate("() => !!document.querySelector('#scoreWrap .beat.on')")
    check('하이라이트', on, '.beat.on 존재')

    page.evaluate('window.__rb.stop()')
    page.wait_for_timeout(150)
    check('멈춤', not page.evaluate('window.__rb.A.playing'), 'playing=false')

    # 3) 빠르기 72
    page.click('button[data-bpm="72"]')
    page.wait_for_timeout(100)
    check('빠르기 72', page.evaluate('window.__rb.state.bpm') == 72, 'bpm=72')
    page.click('button[data-bpm="60"]')
    page.wait_for_timeout(100)

    # 4) 악기 이조 — 알토(E♭)는 기보 G4(392Hz)를 233Hz로
    page.evaluate("window.__rb.setInst('alto')")
    page.wait_for_timeout(80)
    page.evaluate('window.__rb.start()')
    page.wait_for_timeout(4400)
    alto = page.evaluate(PEAK)
    page.evaluate('window.__rb.stop()')
    page.wait_for_timeout(150)
    page.evaluate("window.__rb.setInst('soprano')")
    page.evaluate('window.__rb.start()')
    page.wait_for_timeout(4400)
    sop = page.evaluate(PEAK)
    page.evaluate('window.__rb.stop()')
    check('악기 이조', sop['hz'] > alto['hz'] * 1.2,
          '알토 %.0fHz · 소프라노 %.0fHz' % (alto['hz'], sop['hz']))

    # 4b) 음높이 — 온음계 단이 반음 간격으로 정확히 옮겨지는지 (도레미파솔라시도)
    page.evaluate("window.__rb.setInst('alto')")
    semis = page.evaluate("() => [-2,-1,0,2,4,5,7,9,12].map(s => window.__rb.stepToMidi(s))")
    check('음높이 매핑', semis == [60, 62, 64, 67, 71, 72, 76, 79, 84], '도레미파솔라시도 = %s' % semis)

    # 4c) 멜로디 실음 — 비행기 첫 음 미(E4)를 알토로 = 55 (196Hz)
    bi = page.evaluate("() => { const P=window.__rb.pages; let r=-1; P.forEach((p,i)=>{ if(p.lesson.no===2 && p.item.kind==='song' && p.item.title==='비행기') r=i; }); return r; }")
    page.evaluate('n => window.__rb.go(n)', bi)
    page.wait_for_timeout(200)
    page.evaluate('window.__rb.start()')
    page.wait_for_timeout(4400)
    mel = page.evaluate(PEAK)
    page.evaluate('window.__rb.stop()')
    check('멜로디 실음', 188 < mel['hz'] < 204, '미(E4)→알토 실음 %.0fHz (기대 196Hz)' % mel['hz'])
    page.wait_for_timeout(120)

    # 5) 반복(같이) — 2마디(8박) 곡이 8초 뒤에도 계속
    page.evaluate("window.__rb.setInst('alto')")
    page.evaluate("window.__rb.go(0)")
    page.wait_for_timeout(200)
    page.evaluate("window.__rb.state.repeat='together'")
    page.evaluate('window.__rb.start()')
    page.wait_for_timeout(400 + 8000 + 1500)
    playing = page.evaluate('window.__rb.A.playing')
    check('반복 같이', playing, '12.4초 뒤 재생 중=%s' % playing)
    page.evaluate('window.__rb.stop()')
    page.wait_for_timeout(120)

    # 6) 교대 — 1바퀴(8박) 뒤 짝수 바퀴는 메트로놈만
    page.evaluate("window.__rb.state.repeat='alternate'")
    page.evaluate('window.__rb.go(1)')
    page.wait_for_timeout(150)
    page.evaluate('window.__rb.start()')
    page.wait_for_timeout(150)
    t0 = page.evaluate('window.__rb.A.t0')
    lv2 = beat_levels(page, t0, step, 4, 4 + 8 + 1)   # 둘째 바퀴 첫 박(2박째부터)
    check('교대 짜수 바퀴', max(lv2) < 0.03, '메트로놈만 박 RMS %s' % lv2)
    page.evaluate('window.__rb.stop()')
    page.evaluate("window.__rb.state.repeat='off'")

    check('JS 오류 없음', not errs, str(errs[:3]))

    print('\n'.join(notes))
    print('\n%d checks, %d failures' % (len(notes), len(fails)))
    b.close()

sys.exit(1 if fails else 0)
