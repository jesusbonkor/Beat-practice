/* ══════════════════════════════════════════════════════════════
   박자에 원수갚기 · 1과 시범판
   - 원본: 『박자에 원수갚기』(김주현 지음) 8~11쪽 「1과 한 박 익히기」
   - 한 화면에 한 연습, ◀ 이전 / 다음 ▶ 으로 넘김
   - 4박 예비 카운트 → 음표는 색소폰 톤, 쉼표는 비움
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  /* ─────────── 1. 교재 데이터 (8~11쪽) ─────────── */
  var STAGES = [
    { id: 's1', label: '1단계', name: '한 박을 고르게' },
    { id: 's2', label: '2단계', name: '쉼표 자리 옮기기' },
    { id: 's3', label: '응용 연주곡', name: '아는 노래 불기' }
  ];

  /* measures: 1 = 4분음표, 0 = 4분쉼표 / 멜로디는 음이름, null = 쉼표 */
  var EXERCISES = [
    {
      id: 'e11', stage: 0, no: '연습 1-1', title: '한 박씩 고르게', type: 'rhythm',
      guide: '모든 음을 같은 길이로. 다음 음이 나올 때까지 소리를 끊지 마세요.',
      measures: [[1, 1, 1, 1], [1, 1, 1, 1]], tip: ''
    },
    {
      id: 'e12', stage: 0, no: '연습 1-2', title: '넷째 박 쉬기', type: 'rhythm',
      guide: "'넷'에서 숨을 쉬어도 좋아요. 다음 마디 '하나'에 바로 들어가세요.",
      measures: [[1, 1, 1, 0], [1, 1, 1, 0]], tip: ''
    },
    {
      id: 'e21', stage: 1, no: '연습 2-1', title: '한 박씩 번갈아', type: 'rhythm',
      guide: '따 안 – 쉼 – 따 안 – 쉼. 쉼표에서도 발은 계속 박을 밟습니다.',
      measures: [[1, 0, 1, 0], [1, 0, 1, 0]], tip: ''
    },
    {
      id: 'e22', stage: 1, no: '연습 2-2', title: '첫 박 쉬기', type: 'rhythm',
      guide: "가장 어려운 연습! '하나'는 마음속으로 세고 '둘'에서 들어갑니다.",
      measures: [[0, 1, 1, 1], [0, 1, 1, 1]], tip: ''
    },
    {
      id: 'e23', stage: 1, no: '연습 2-3', title: '섞어서', type: 'rhythm',
      guide: '두 마디를 이어서. 익숙해지면 ♩ = 72로 올려 보세요.',
      measures: [[1, 1, 0, 1], [0, 1, 1, 1]],
      tip: '쉼표는 "멈춤"이 아니라 "소리 없는 한 박"입니다. 소리를 낼 때도, 쉴 때도 박은 끝까지 셉니다.'
    },
    {
      id: 'e31', stage: 2, no: '응용 1', title: '작은 별', sub: '프랑스 민요', type: 'melody',
      guide: "4분음표와 4분쉼표만으로 부르는 '반짝반짝 작은 별'. 쉼표에서 숨을 쉬세요.",
      measures: [
        ['C4', 'C4', 'G4', 'G4'], ['A4', 'A4', 'G4', null],
        ['F4', 'F4', 'E4', 'E4'], ['D4', 'D4', 'C4', null],
        ['G4', 'G4', 'F4', 'F4'], ['E4', 'E4', 'D4', null],
        ['F4', 'F4', 'E4', 'E4'], ['D4', 'D4', 'C4', null]
      ],
      tip: '낮은 도(C)는 덧줄 위의 음. 새끼손가락을 미리 준비하세요.'
    },
    {
      id: 'e32', stage: 2, no: '응용 2', title: '비야 비야 그쳐라', sub: '영국 동요 · Rain, Rain, Go Away', type: 'melody',
      guide: '놀이할 때 부르는 영국 동요. 솔·미·라 세 음으로 부릅니다.',
      measures: [
        ['G4', null, 'E4', null], ['G4', 'G4', 'E4', null],
        ['G4', 'G4', 'E4', 'A4'], ['G4', 'G4', 'E4', null],
        ['A4', null, 'G4', null], ['A4', 'A4', 'G4', null],
        ['E4', 'G4', 'E4', 'D4'], ['C4', null, null, null]
      ],
      tip: "쉼표 자리는 손뼉 대신 무릎을 '탁'."
    }
  ];

  var CHECKS = [
    { k: 'clap', label: '손뼉' },
    { k: 'count', label: '세기/노래' },
    { k: 'sax', label: '색소폰' }
  ];

  var SOLFA = { C: '도', D: '레', E: '미', F: '파', G: '솔', A: '라', B: '시' };
  var DIAT = { C: 0, D: 1, E: 2, F: 3, G: 4, A: 5, B: 6 };
  var MIDI0 = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  var G_TONE = 67; // 색소폰 솔(G4) — 기보음

  /* ── 악기 — 악보는 기보음 그대로, 소리는 실음(콘서트 피치) ── */
  var INSTS = [
    { id: 'soprano', name: '소프라노', key: 'B♭', tr: 2, read: '장2도 아래' },
    { id: 'alto', name: '알토', key: 'E♭', tr: 9, read: '장6도 아래' },
    { id: 'tenor', name: '테너', key: 'B♭', tr: 14, read: '장9도 아래' },
    { id: 'baritone', name: '바리톤', key: 'E♭', tr: 21, read: '장13도 아래' }
  ];
  var INST_BY_ID = {};
  INSTS.forEach(function (i) { INST_BY_ID[i.id] = i; });
  function curInst() { return INST_BY_ID[state.inst] || INST_BY_ID.alto; }
  function transOf() { return curInst().tr; }
  function soundMidi(notated) { return notated - transOf(); }

  function midiOf(name) {
    var m = /^([A-G])(-?\d)$/.exec(name);
    return MIDI0[m[1]] + (parseInt(m[2], 10) + 1) * 12;
  }
  function stepOf(name) { // E4(막내줄) 기준 온음계 단수
    var m = /^([A-G])(-?\d)$/.exec(name);
    return (parseInt(m[2], 10) * 7 + DIAT[m[1]]) - (4 * 7 + 2);
  }

  /* 연습 → 박 배열 */
  function beatsOf(ex) {
    var out = [];
    ex.measures.forEach(function (meas, mi) {
      meas.forEach(function (v, bi) {
        if (ex.type === 'rhythm') {
          out.push(v ? { kind: 'n', midi: null, meas: mi, num: bi + 1 } : { kind: 'r', midi: null, meas: mi, num: bi + 1 });
        } else {
          out.push(v ? { kind: 'n', midi: midiOf(v), name: v, solfa: SOLFA[v[0]], meas: mi, num: bi + 1 }
            : { kind: 'r', midi: null, meas: mi, num: bi + 1 });
        }
      });
    });
    return out;
  }
  EXERCISES.forEach(function (ex) { ex.beats = beatsOf(ex); });

  /* ─────────── 2. 저장 ─────────── */
  var SKEY = 'rhythmbook1.v1';
  var state = { bpm: 60, metro: true, repeat: 'off', inst: 'alto', checks: {}, pos: 0 };

  var REPEAT_MODES = ['off', 'together', 'alternate'];

  function load() {
    try {
      var raw = localStorage.getItem(SKEY);
      if (!raw) return;
      var o = JSON.parse(raw) || {};
      if (o.bpm === 60 || o.bpm === 72) state.bpm = o.bpm;
      if (typeof o.metro === 'boolean') state.metro = o.metro;
      if (typeof o.repeat === 'string' && REPEAT_MODES.indexOf(o.repeat) >= 0) state.repeat = o.repeat;
      else if (typeof o.repeat === 'boolean') state.repeat = o.repeat ? 'together' : 'off';
      if (typeof o.inst === 'string' && INST_BY_ID[o.inst]) state.inst = o.inst;
      if (o.checks && typeof o.checks === 'object') state.checks = o.checks;
      if (typeof o.pos === 'number' && o.pos >= 0 && o.pos <= EXERCISES.length) state.pos = o.pos;
    } catch (e) { /* 무시 */ }
  }
  function save() {
    try { localStorage.setItem(SKEY, JSON.stringify(state)); } catch (e) { /* 무시 */ }
  }

  /* ─────────── 3. 작은 도우미 ─────────── */
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  /* ─────────── 4. 악보 그리기 (SVG) ─────────── */
  var W = 360;

  /* 4분쉼표 글리프(중심 0,0 · 높이 30) */
  var REST_D = 'M2.6 -14.6L5 -10L-2.6 -4.4L5.2 0.6L-2.8 5.6L2.6 10.2C4.4 11.8 3.6 14.2 -0.8 14.8';

  function band(x, y, w, h, rx) {
    return '<rect class="band" x="' + x.toFixed(2) + '" y="' + y.toFixed(2) + '" width="' + w.toFixed(2) +
      '" height="' + h.toFixed(2) + '" rx="' + (rx || 8) + '"/>';
  }

  /* ── 단선 리듬 악보 (1단계·2단계) — 한 마디씩 크게 ── */
  function scoreRhythm(ex) {
    var W2 = 360, musicL = 66, musicR = 348, cell = (musicR - musicL) / 4;
    var stride = 160, top0 = 62;
    var H = top0 + (ex.measures.length - 1) * stride + 78 + 8;
    var staff = '', beats = '';

    ex.measures.forEach(function (meas, mi) {
      var line = top0 + mi * stride;
      var last = mi === ex.measures.length - 1;
      staff += '<line class="sf-line" x1="10" y1="' + line + '" x2="' + musicR + '" y2="' + line + '"/>';
      if (mi === 0) {
        staff += '<text class="sf-time" x="38" y="' + (line + 7) + '" font-size="28">4</text>';
        staff += '<text class="sf-time" x="38" y="' + (line + 31) + '" font-size="28">4</text>';
      }
      if (last) {
        staff += '<line class="sf-bar" x1="' + (musicR - 9) + '" y1="' + (line - 20) + '" x2="' + (musicR - 9) + '" y2="' + (line + 20) + '"/>';
        staff += '<line class="sf-bar-thick" x1="' + (musicR - 2) + '" y1="' + (line - 20) + '" x2="' + (musicR - 2) + '" y2="' + (line + 20) + '"/>';
      } else {
        staff += '<line class="sf-bar" x1="' + musicR + '" y1="' + (line - 20) + '" x2="' + musicR + '" y2="' + (line + 20) + '"/>';
      }

      for (var bi = 0; bi < 4; bi++) {
        var i = mi * 4 + bi;
        var b = ex.beats[i];
        var cx = musicL + cell * bi + cell / 2;
        var g = '<g class="beat" data-i="' + i + '">';
        g += band(cx - cell / 2 + 3, line - 60, cell - 6, 146, 12);
        if (b.kind === 'n') {
          g += '<line class="stem" x1="' + (cx + 9.4) + '" y1="' + (line - 1) + '" x2="' + (cx + 9.4) + '" y2="' + (line - 54) + '"/>';
          g += '<ellipse class="nh" cx="' + cx + '" cy="' + line + '" rx="10.6" ry="7.7" transform="rotate(-16 ' + cx + ' ' + line + ')"/>';
        } else {
          g += '<path class="rest" d="' + REST_D + '" transform="translate(' + cx + ',' + line + ') scale(1.38)"/>';
        }
        g += '<text class="bnum' + (b.kind === 'r' ? ' rest-t' : '') + '" x="' + cx + '" y="' + (line + 40) + '" font-size="21">' +
          (b.kind === 'r' ? '(' + b.num + ')' : b.num) + '</text>';
        if (b.kind === 'n') {
          g += '<text class="lyr" x="' + cx + '" y="' + (line + 76) + '" font-size="23.5"><tspan>따</tspan><tspan class="soft" dx="1">&#160;안</tspan></text>';
        } else {
          g += '<text class="lyr rest-t" x="' + cx + '" y="' + (line + 76) + '" font-size="23.5">쉼</text>';
        }
        g += '</g>';
        beats += g;
      }
    });
    return { svg: wrap(W2, H, staff + beats), H: H, count: ex.beats.length, cell: cell };
  }

  /* ── 오선 멜로디 악보 (응용 연주곡) — 한 줄에 두 마디 ── */
  var CLEF = 'm12.049 3.5296c0.305 3.1263-2.019 5.6563-4.0772 7.7014-0.9349 0.897-0.155 0.148-0.6437 0.594-0.1022-0.479-0.2986-1.731-0.2802-2.11 0.1304-2.6939 2.3198-6.5875 4.2381-8.0236 0.309 0.5767 0.563 0.6231 0.763 1.8382zm0.651 16.142c-1.232-0.906-2.85-1.144-4.3336-0.885-0.1913-1.255-0.3827-2.51-0.574-3.764 2.3506-2.329 4.9066-5.0322 5.0406-8.5394 0.059-2.232-0.276-4.6714-1.678-6.4836-1.7004 0.12823-2.8995 2.156-3.8019 3.4165-1.4889 2.6705-1.1414 5.9169-0.57 8.7965-0.8094 0.952-1.9296 1.743-2.7274 2.734-2.3561 2.308-4.4085 5.43-4.0046 8.878 0.18332 3.334 2.5894 6.434 5.8702 7.227 1.2457 0.315 2.5639 0.346 3.8241 0.099 0.2199 2.25 1.0266 4.629 0.0925 6.813-0.7007 1.598-2.7875 3.004-4.3325 2.192-0.5994-0.316-0.1137-0.051-0.478-0.252 1.0698-0.257 1.9996-1.036 2.26-1.565 0.8378-1.464-0.3998-3.639-2.1554-3.358-2.262 0.046-3.1904 3.14-1.7356 4.685 1.3468 1.52 3.833 1.312 5.4301 0.318 1.8125-1.18 2.0395-3.544 1.8325-5.562-0.07-0.678-0.403-2.67-0.444-3.387 0.697-0.249 0.209-0.059 1.193-0.449 2.66-1.053 4.357-4.259 3.594-7.122-0.318-1.469-1.044-2.914-2.302-3.792zm0.561 5.757c0.214 1.991-1.053 4.321-3.079 4.96-0.136-0.795-0.172-1.011-0.2626-1.475-0.4822-2.46-0.744-4.987-1.116-7.481 1.6246-0.168 3.4576 0.543 4.0226 2.184 0.244 0.577 0.343 1.197 0.435 1.812zm-5.1486 5.196c-2.5441 0.141-4.9995-1.595-5.6343-4.081-0.749-2.153-0.5283-4.63 0.8207-6.504 1.1151-1.702 2.6065-3.105 4.0286-4.543 0.183 1.127 0.366 2.254 0.549 3.382-2.9906 0.782-5.0046 4.725-3.215 7.451 0.5324 0.764 1.9765 2.223 2.7655 1.634-1.102-0.683-2.0033-1.859-1.8095-3.227-0.0821-1.282 1.3699-2.911 2.6513-3.198 0.4384 2.869 0.9413 6.073 1.3797 8.943-0.5054 0.1-1.0211 0.143-1.536 0.143z';

  function scoreMelody(ex) {
    var s = 9, musicL = 52, musicR = 350, perSys = 2;
    var systems = Math.ceil(ex.measures.length / perSys);
    var cell = (musicR - musicL) / (perSys * 4);
    var top0 = 26, stride = 100, staffH = 4 * s;
    var H = top0 + (systems - 1) * stride + staffH + 46 + 8;

    var staff = '', beats = '';
    for (var sy = 0; sy < systems; sy++) {
      var top = top0 + sy * stride, bot = top + staffH;
      var sysStartMeasure = sy * perSys;
      var lastSys = sy === systems - 1;
      for (var k = 0; k < 5; k++) {
        staff += '<line class="sf-line" x1="8" y1="' + (top + k * s) + '" x2="' + musicR + '" y2="' + (top + k * s) + '"/>';
      }
      /* 높은음자리표: 원본 좌표(5선 간격 24, G4 = 123.638)를 이 오선에 맞춤 */
      var kk = (6.8 * s) / 40.77, tx = 8 - 0.4 * kk, ty = (bot + 0.6 * s + 8) - 40.77 * kk;
      staff += '<g class="sf-clef" transform="translate(' + tx.toFixed(2) + ',' + ty.toFixed(2) + ') scale(' + kk.toFixed(4) + ')">' +
        '<path d="' + CLEF + '"/></g>';
      if (sy === 0) {
        staff += '<text class="sf-time" x="41" y="' + (top + 2 * s + 1) + '" font-size="16">4</text>';
        staff += '<text class="sf-time" x="41" y="' + (top + 4 * s + 1) + '" font-size="16">4</text>';
      }
      staff += '<text class="sf-mnum" x="' + (musicL + 1) + '" y="' + (top - 8) + '">' + (sysStartMeasure + 1) + '</text>';

      for (var m = 0; m <= perSys; m++) {
        var bx = musicL + cell * 4 * m;
        if (m === 0) continue;
        if (m < perSys || !lastSys) {
          staff += '<line class="sf-bar" x1="' + bx + '" y1="' + top + '" x2="' + bx + '" y2="' + bot + '"/>';
        } else {
          staff += '<line class="sf-bar" x1="' + (bx - 8) + '" y1="' + top + '" x2="' + (bx - 8) + '" y2="' + bot + '"/>';
          staff += '<line class="sf-bar-thick" x1="' + (bx - 1.8) + '" y1="' + top + '" x2="' + (bx - 1.8) + '" y2="' + bot + '"/>';
        }
      }

      for (var b = 0; b < perSys * 4; b++) {
        var idx = sysStartMeasure * 4 + b;
        if (idx >= ex.beats.length) break;
        var beat = ex.beats[idx];
        var cx = musicL + cell * b + cell / 2;
        var gb = '<g class="beat" data-i="' + idx + '">';
        gb += band(cx - cell / 2 + 2, top - 17, cell - 4, (bot + 46 + 6) - (top - 17), 9);
        if (beat.kind === 'n') {
          var d = stepOf(beat.name), ny = bot - d * (s / 2);
          if (d <= -2) gb += '<line class="sf-ledger" x1="' + (cx - 12) + '" y1="' + ny + '" x2="' + (cx + 12) + '" y2="' + ny + '"/>';
          gb += '<line class="stem" x1="' + (cx + 8.6) + '" y1="' + (ny - 1) + '" x2="' + (cx + 8.6) + '" y2="' + (ny - 36) + '"/>';
          gb += '<ellipse class="nh" cx="' + cx + '" cy="' + ny + '" rx="9.2" ry="6.9" transform="rotate(-16 ' + cx + ' ' + ny + ')"/>';
        } else {
          gb += '<path class="rest" d="' + REST_D + '" transform="translate(' + cx + ',' + (top + 2 * s) + ') scale(1.3)"/>';
        }
        gb += '<text class="bnum' + (beat.kind === 'r' ? ' rest-t' : '') + '" x="' + cx + '" y="' + (bot + 23) + '" font-size="14">' +
          (beat.kind === 'r' ? '(' + beat.num + ')' : beat.num) + '</text>';
        gb += '<text class="lyr' + (beat.kind === 'r' ? ' rest-t' : '') + '" x="' + cx + '" y="' + (bot + 45) + '" font-size="16.5">' +
          (beat.kind === 'r' ? '쉼' : beat.solfa) + '</text>';
        gb += '</g>';
        beats += gb;
      }
    }
    return { svg: wrap(W, H, staff + beats), H: H, count: ex.beats.length, cell: cell };
  }

  function wrap(w, h, body) {
    return '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="연습 악보">' + body + '</svg>';
  }

  function buildScore(ex) {
    return ex.type === 'rhythm' ? scoreRhythm(ex) : scoreMelody(ex);
  }

  /* ─────────── 5. 오디오 ─────────── */
  var A = {
    ctx: null, master: null, playing: false, raf: 0, sched: [],
    t0: 0, step: 1, ex: null, lastIdx: -999, srcs: [], nodes: [], total: 0, countIn: 4,
    schedEnd: 0, cycles: 0
  };

  function ensureCtx() {
    if (A.ctx) return A.ctx;
    var Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    var ctx = new Ctx();
    var comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -16; comp.knee.value = 20; comp.ratio.value = 3.4;
    comp.attack.value = 0.006; comp.release.value = 0.25;
    comp.connect(ctx.destination);
    var master = ctx.createGain();
    master.gain.value = 0.9;
    master.connect(comp);
    A.ctx = ctx; A.master = master;
    return ctx;
  }

  /* 클릭 핸들러 안에서 동기적으로: 컨텍스트 생성 → resume() → 1샘플 무음 재생 */
  function unlockAudio() {
    var ctx = ensureCtx();
    if (!ctx) return null;
    try {
      var src = ctx.createBufferSource();
      src.buffer = ctx.createBuffer(1, 1, ctx.sampleRate);
      src.connect(ctx.destination);
      src.start(0);
    } catch (e) { }
    if (ctx.state !== 'running') { try { ctx.resume(); } catch (e) { } }
    return ctx;
  }

  /* 표지 버튼을 누르는 순간 오디오를 미리 깨워 둡니다 (안드로이드 첫 소리 문제 방지) */
  function warmUpAudio() {
    var ctx = unlockAudio();
    if (!ctx) return;
    try {
      var b = ctx.createBuffer(1, 1, ctx.sampleRate);
      var s = ctx.createBufferSource();
      s.buffer = b; s.connect(ctx.destination); s.start(0);
      var o = ctx.createOscillator(), g = ctx.createGain();
      g.gain.value = 0.0008;
      o.frequency.value = 440; o.type = 'sine';
      o.connect(g); g.connect(ctx.destination);
      var t = ctx.currentTime + 0.01;
      o.start(t); o.stop(t + 0.06);
    } catch (e) { }
  }

  function clickAt(t, accent) {
    var ctx = A.ctx;
    var g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(accent ? 0.42 : 0.22, t + 0.003);
    g.gain.exponentialRampToValueAtTime(0.0001, t + (accent ? 0.085 : 0.055));
    g.connect(A.master);
    var o = ctx.createOscillator();
    o.type = 'sine';
    o.frequency.setValueAtTime(accent ? 1568 : 1046, t);
    o.connect(g);
    o.start(t); o.stop(t + 0.12);
    A.nodes.push(g); A.srcs.push(o);
  }

  /* 색소폰 느낌의 톤 (배음 + 약한 비브라토)
     — 테너·바리톤의 낮은 실음도 휴대폰 스피커에서 들리도록 저역은 배음을 더 넣는다 */
  function toneAt(midi, t, dur) {
    var ctx = A.ctx;
    var f = 440 * Math.pow(2, (midi - 69) / 12);
    var parts, peak;
    if (midi < 50) {          /* 바리톤 저역 (E♭2~B♭3 부근) */
      parts = [[1, 0.40], [2, 0.50], [3, 0.40], [4, 0.28], [5, 0.18], [6, 0.12], [7, 0.08], [8, 0.05]];
      peak = 0.40;
    } else if (midi < 58) {   /* 테너·알토 저역 */
      parts = [[1, 0.52], [2, 0.40], [3, 0.26], [4, 0.16], [5, 0.10], [6, 0.06], [7, 0.035]];
      peak = 0.36;
    } else {
      parts = [[1, 0.62], [2, 0.26], [3, 0.13], [4, 0.07], [5, 0.035]];
      peak = 0.34;
    }
    var g = ctx.createGain();
    var lp = ctx.createBiquadFilter();
    lp.type = 'lowpass'; lp.frequency.value = Math.min(5200, f * 9 + 700); lp.Q.value = 0.5;
    g.connect(lp); lp.connect(A.master);

    var lfo = ctx.createOscillator();
    lfo.type = 'sine'; lfo.frequency.value = 5.1;
    var lfoG = ctx.createGain(); lfoG.gain.value = f * 0.0055;
    lfo.connect(lfoG);
    lfo.start(t); lfo.stop(t + dur + 0.15);
    A.srcs.push(lfo);

    parts.forEach(function (p) {
      var o = ctx.createOscillator();
      o.type = 'sine';
      o.frequency.value = f * p[0];
      if (p[0] > 1) { try { lfoG.connect(o.detune); } catch (e) { } }
      var og = ctx.createGain(); og.gain.value = p[1];
      o.connect(og); og.connect(g);
      o.start(t); o.stop(t + dur + 0.15);
      A.srcs.push(o);
    });

    var sus = peak * 0.72, end = t + dur;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + 0.028);
    g.gain.exponentialRampToValueAtTime(sus, t + Math.min(0.18, dur * 0.45));
    g.gain.setValueAtTime(sus, Math.max(t + 0.04, end - 0.06));
    g.gain.exponentialRampToValueAtTime(0.0001, end);
    A.nodes.push(g);
  }

  function clearAudio() {
    A.srcs.forEach(function (o) { try { o.stop(0); } catch (e) { } try { o.disconnect(); } catch (e) { } });
    A.nodes.forEach(function (n) { try { n.disconnect(); } catch (e) { } });
    A.srcs = []; A.nodes = [];
  }

  /* 한 마디(연습) 한 바퀴를 예약한다 — 반복이 켜져 있으면 바퀴마다 이어서 부른다.
     교대 모드의 짜수 바퀴는 악기 소리를 빼고 메트로놈만 울린다(혼자 부는 차례). */
  function scheduleCycle(startT) {
    var ex = A.ex, step = A.step, n = ex.beats.length, i, b, t, m;
    var num = A.cycles + 1;                                   /* 1부터 세는 바퀴 */
    var silent = (state.repeat === 'alternate') && (num % 2 === 0);
    var metroOn = silent ? true : state.metro;
    for (i = 0; i < n; i++) {
      b = ex.beats[i];
      t = startT + i * step;
      m = null;
      if (b.kind === 'n' && !silent) {
        m = soundMidi(b.midi == null ? G_TONE : b.midi);
        toneAt(m, t, step * 0.96);
      } else if (b.kind === 'n') {
        m = soundMidi(b.midi == null ? G_TONE : b.midi); /* 눈으로만 확인하는 실음 */
      }
      if (metroOn) clickAt(t, i % 4 === 0);
      A.sched.push({ i: i, t: t, m: m, c: num });
    }
    A.schedEnd = startT + n * step;
    A.cycles = num;
    A.total = A.schedEnd;
  }

  function startPlay(ex) {
    var ctx = unlockAudio();
    if (!ctx) { setStatus('이 브라우저에서는 소리를 낼 수 없습니다'); return; }
    if (A.playing) stopPlay(true);
    A.ex = ex;
    A.step = 60 / state.bpm;
    A.lastIdx = -999;
    A.sched = [];
    A.cycles = 0;
    var lead = 0.22;
    var t0 = ctx.currentTime + lead;
    A.t0 = t0;
    var k;
    for (k = 0; k < A.countIn; k++) {
      var tc = t0 + k * A.step;
      A.sched.push({ i: k - A.countIn, t: tc });
      clickAt(tc, k === 0);
    }
    A.schedEnd = t0 + A.countIn * A.step;
    scheduleCycle(A.schedEnd);
    A.playing = true;
    paintPlay(true);
    paintCycle(state.repeat !== 'off', 1);
    tick();
  }

  function stopPlay(quiet) {
    A.playing = false;
    if (A.raf) { cancelAnimationFrame(A.raf); A.raf = 0; }
    clearAudio();
    paintHighlight(-1);
    setLamp(-1);
    paintPlay(false);
    paintCycle(false, 1);
    if (!quiet) setStatus('멈췄습니다. 다시 들으려면 ▶');
  }

  function tick() {
    if (!A.playing) return;
    var ctx = A.ctx;
    var now = ctx.currentTime;

    /* 반복: 다음 바퀴를 미리 예약해 소리가 끊기지 않게 한다 */
    if (state.repeat !== 'off') {
      var guard = 0;
      while (A.schedEnd - now < 0.5 && guard++ < 8) scheduleCycle(A.schedEnd);
    }

    if (now >= A.schedEnd - 0.02) {
      A.playing = false;
      if (A.raf) { cancelAnimationFrame(A.raf); A.raf = 0; }
      clearAudio();
      paintHighlight(-1);
      setLamp(-1);
      paintPlay(false);
      paintCycle(false, 1);
      setStatus('끝! 다시 들으려면 ▶ · 다음 연습은 아래 <b>다음 ▶</b>');
      return;
    }

    var n = A.ex.beats.length;
    var g = Math.floor((now - A.t0) / A.step) - A.countIn;
    var idx = (g >= 0 && state.repeat !== 'off') ? (g % n) : g;
    if (idx !== A.lastIdx) {
      A.lastIdx = idx;
      paintHighlight(idx);
    }
    if (state.repeat !== 'off') paintCycle(true, Math.floor(Math.max(0, g) / n) + 1);
    A.raf = requestAnimationFrame(tick);
  }

  /* ─────────── 6. 화면 ─────────── */
  var el = {};
  ['cover', 'practice', 'coverStart', 'toCover', 'progress', 'posNow', 'posAll', 'stages', 'card',
    'stageBadge', 'exNo', 'exTitle', 'exGuide', 'checks', 'status', 'statusTxt', 'scoreWrap',
    'exTip', 'playBtn', 'pbIco', 'pbTxt', 'bpmSeg', 'metroBtn', 'repBtn', 'prevBtn', 'nextBtn', 'dots',
    'doneCard', 'doneNum', 'againBtn', 'doneCover', 'sheet', 'sheetClose', 'sheetOk', 'openGuide',
    'lamps', 'mascot', 'instChip', 'instChipTxt', 'coverInst', 'instSheet', 'instList', 'instClose', 'instOk',
    'repIco', 'repLbl', 'cycleBadge'
  ].forEach(function (id) { el[id] = document.getElementById(id); });

  var TOTAL = EXERCISES.length + 1; // 마지막은 완료 화면
  var lastIdx = -999;

  function curIdx() { return state.pos; }

  function renderStages() {
    el.stages.innerHTML = STAGES.map(function (st, i) {
      return '<button type="button" data-stage="' + i + '">' + esc(st.label) + '</button>';
    }).join('');
  }

  function renderDots() {
    var html = '';
    for (var i = 0; i < TOTAL; i++) html += '<i data-dot="' + i + '"></i>';
    el.dots.innerHTML = html;
  }

  function paintDots() {
    $$('i', el.dots).forEach(function (d, i) {
      d.className = i === state.pos ? 'on' : (i < state.pos ? 'done' : '');
    });
  }

  function paintStages() {
    var active = state.pos < EXERCISES.length ? EXERCISES[state.pos].stage : 2;
    $$('button', el.stages).forEach(function (b, i) {
      b.className = i === active ? 'on' : '';
      b.setAttribute('aria-current', i === active ? 'step' : 'false');
    });
  }

  function renderChecks(ex) {
    var got = state.checks[ex.id] || {};
    el.checks.innerHTML = CHECKS.map(function (c) {
      var on = !!got[c.k];
      return '<li><button type="button" data-check="' + c.k + '" aria-pressed="' + on + '">' +
        '<span class="cb" aria-hidden="true">✓</span><span>' + esc(c.label) + '</span></button></li>';
    }).join('');
  }

  function paintChecks() {
    if (state.pos >= EXERCISES.length) return;
    var ex = EXERCISES[state.pos];
    var got = state.checks[ex.id] || {};
    $$('button[data-check]', el.checks).forEach(function (b) {
      b.setAttribute('aria-pressed', got[b.getAttribute('data-check')] ? 'true' : 'false');
    });
  }

  function doneCount() {
    var n = 0;
    EXERCISES.forEach(function (ex) {
      var got = state.checks[ex.id] || {};
      CHECKS.forEach(function (c) { if (got[c.k]) n++; });
    });
    return n;
  }

  function setStatus(html) {
    el.statusTxt.innerHTML = html;
  }

  function idleStatus(ex) {
    var bpm = state.bpm;
    setStatus('▶ 를 누르면 <b>4박 예비</b> 뒤 ♩=' + bpm + '로 시작합니다');
  }

  var score = null;

  function render() {
    var pos = state.pos;
    var isDone = pos >= EXERCISES.length;
    el.card.hidden = isDone;
    el.doneCard.hidden = !isDone;
    el.posNow.textContent = String(pos + 1);
    el.posAll.textContent = String(TOTAL);
    el.prevBtn.disabled = pos <= 0;
    el.nextBtn.disabled = pos >= TOTAL - 1;
    el.nextBtn.innerHTML = pos >= TOTAL - 2 ? '완료 <span aria-hidden="true">▶</span>' : '다음 <span aria-hidden="true">▶</span>';
    paintDots();

    if (isDone) {
      var n = doneCount();
      el.doneNum.textContent = n + ' / ' + (EXERCISES.length * CHECKS.length);
      $$('button', el.stages).forEach(function (b) { b.className = ''; });
      return;
    }

    var ex = EXERCISES[pos];
    el.stageBadge.textContent = STAGES[ex.stage].label;
    el.stageBadge.className = 'stage-badge' + (ex.stage === 2 ? ' res' : '');
    el.exNo.textContent = ex.no + (ex.sub ? ' · ' + ex.sub : '');
    el.exTitle.textContent = ex.title;
    el.exGuide.textContent = ex.guide;
    el.exTip.textContent = ex.tip || '';
    el.exTip.hidden = !ex.tip;

    renderChecks(ex);
    setLamp(-1);
    score = buildScore(ex);
    el.scoreWrap.innerHTML = score.svg;
    if (el.cycleBadge) el.scoreWrap.appendChild(el.cycleBadge);
    idleStatus(ex);
    paintPlay(false);
    paintStages();
    lastIdx = -999;
  }

  function go(pos, opts) {
    if (pos < 0) pos = 0;
    if (pos > TOTAL - 1) pos = TOTAL - 1;
    if (A.playing) stopPlay(true);
    state.pos = pos;
    save();
    render();
    if (!opts || !opts.noScroll) el.card.scrollTop = 0;
  }

  function paintPlay(on) {
    el.playBtn.className = 'play-btn' + (on ? ' on' : '');
    el.pbIco.textContent = on ? '■' : '▶';
    el.pbTxt.textContent = on ? '멈춤' : '리듬 듣기';
    el.playBtn.setAttribute('aria-label', on ? '멈춤' : '리듬 듣기');
    el.playBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  function paintRepeat() {
    var m = state.repeat;
    el.repBtn.setAttribute('data-mode', m);
    el.repBtn.setAttribute('aria-pressed', m === 'off' ? 'false' : 'true');
    el.repBtn.setAttribute('aria-label',
      '반복: ' + (m === 'off' ? '끔' : (m === 'together' ? '같이 반복' : '교대 반복')) + ' — 누르면 바뀝니다');
    el.repIco.textContent = m === 'alternate' ? '🥁' : (m === 'together' ? '🎵' : '🔁');
    el.repLbl.textContent = m === 'alternate' ? '교대' : (m === 'together' ? '같이' : '반복');
  }

  /* 지금 몇 번째 바퀴인지 알려 주는 배지 (교대 모드의 짜수 바퀴는 '혼자 불어 보기') */
  var cycleShown = '';
  function paintCycle(show, num) {
    var b = el.cycleBadge;
    if (!b) return;
    if (!show || state.repeat === 'off') {
      if (!b.hidden) { b.hidden = true; cycleShown = ''; }
      return;
    }
    var solo = (state.repeat === 'alternate') && (num % 2 === 0);
    var key = solo ? 'solo' : 'sound';
    if (cycleShown === key && !b.hidden) return;
    cycleShown = key;
    b.hidden = false;
    b.className = 'cycle-badge' + (solo ? ' solo' : '');
    b.textContent = solo ? '🥁 메트로놈만 · 혼자 불어 보기' : '🎵 소리 + 박자';
  }

  function paintInst() {
    var it = curInst();
    el.instChipTxt.textContent = it.name + ' ' + it.key;
    el.instChip.setAttribute('aria-label', '악기 바꾸기 — 지금 ' + it.name + ' ' + it.key);
    if (el.coverInst) {
      $$('button[data-inst]', el.coverInst).forEach(function (b) {
        var on = b.getAttribute('data-inst') === it.id;
        b.className = on ? 'on' : '';
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        var d = INST_BY_ID[b.getAttribute('data-inst')];
        if (d) b.title = d.name + ' ' + d.key;
      });
    }
    if (el.instList) {
      $$('button[data-inst]', el.instList).forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-inst') === it.id ? 'true' : 'false');
      });
    }
  }

  function renderInstList() {
    if (!el.instList) return;
    el.instList.innerHTML = INSTS.map(function (i) {
      return '<li><button type="button" data-inst="' + i.id + '" aria-pressed="false">' +
        '<span class="il-name">' + i.name + '</span>' +
        '<span class="il-key">' + i.key + '</span>' +
        '<span class="il-sub">' + i.read + '</span>' +
        '<span class="il-check" aria-hidden="true">✓</span>' +
        '</button></li>';
    }).join('');
  }

  function setInst(id) {
    if (!INST_BY_ID[id]) return;
    if (state.inst === id) { paintInst(); return; }
    state.inst = id;
    save();
    paintInst();
    if (A.playing) { var ex = A.ex; stopPlay(true); startPlay(ex); }
  }

  function setLamp(n) {
    if (!el.lamps) return;
    $$('i', el.lamps).forEach(function (d, i) {
      d.className = i === n ? ('on' + (i === 0 ? ' first' : '')) : '';
    });
  }

  function bop() {
    if (!el.mascot) return;
    el.mascot.classList.remove('bop');
    /* 리플로우를 강제해 애니메이션을 다시 시작 */
    void el.mascot.offsetWidth;
    el.mascot.classList.add('bop');
  }

  function paintHighlight(idx) {
    if (idx === lastIdx) return;
    lastIdx = idx;
    var wrapEl = el.scoreWrap;
    $$('.beat', wrapEl).forEach(function (b) {
      b.classList.remove('on');
    });
    if (idx < 0) {
      if (A.playing) { setLamp(idx + A.countIn); bop(); countStatus(idx); }
      else setLamp(-1);
      return;
    }
    var target = wrapEl.querySelector('.beat[data-i="' + idx + '"]');
    if (target) target.classList.add('on');
    var ex = EXERCISES[state.pos];
    if (ex && ex.beats[idx]) setLamp(ex.beats[idx].num - 1);
    bop();
    beatStatus(idx);
  }

  function countStatus(idx) {
    if (idx >= -A.countIn && idx < 0) {
      var n = idx + A.countIn + 1;
      var parts = ['1', '2', '3', '4'].map(function (v, i) {
        return (i + 1) === n ? '<b>' + v + '</b>' : v;
      });
      setStatus('예비 <span class="cnt">' + parts.join(' · ') + '</span>');
    }
  }

  function beatStatus(idx) {
    if (state.pos >= EXERCISES.length) return;
    var ex = EXERCISES[state.pos];
    var b = ex.beats[idx];
    if (!b) return;
    var what = b.kind === 'r' ? '쉼' : (ex.type === 'melody' ? b.solfa : '따 안');
    setStatus('마디 <span class="cnt">' + (b.meas + 1) + '</span> · 박 <span class="cnt">' + b.num + '</span> · <b>' + what + '</b>');
  }

  /* ─────────── 7. 이벤트 ─────────── */
  function openGuide() {
    el.sheet.hidden = false;
    document.body.classList.add('sheet-open');
    el.sheetClose.focus();
  }
  function closeGuide() {
    el.sheet.hidden = true;
    document.body.classList.remove('sheet-open');
    el.openGuide.focus();
  }
  function openInst() {
    el.instSheet.hidden = false;
    document.body.classList.add('sheet-open');
    el.instClose.focus();
  }
  function closeInst() {
    el.instSheet.hidden = true;
    document.body.classList.remove('sheet-open');
    el.instChip.focus();
  }

  function bind() {
    el.coverStart.addEventListener('click', function () {
      warmUpAudio(); // 첫 터치에서 오디오 잠금 해제 + 워밍업
      el.cover.hidden = true;
      el.practice.hidden = false;
      render();
    });

    el.practice.addEventListener('pointerdown', function () {
      if (!A.warmed) { A.warmed = true; warmUpAudio(); }
    }, { passive: true });

    el.toCover.addEventListener('click', function () {
      if (A.playing) stopPlay(true);
      el.practice.hidden = true;
      el.cover.hidden = false;
    });

    el.openGuide.addEventListener('click', openGuide);
    el.sheetClose.addEventListener('click', closeGuide);
    el.sheetOk.addEventListener('click', closeGuide);
    el.sheet.addEventListener('click', function (e) { if (e.target === el.sheet) closeGuide(); });

    el.checks.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-check]');
      if (!b || state.pos >= EXERCISES.length) return;
      var ex = EXERCISES[state.pos];
      var key = b.getAttribute('data-check');
      var got = state.checks[ex.id] || (state.checks[ex.id] = {});
      got[key] = !got[key];
      save();
      paintChecks();
    });

    el.playBtn.addEventListener('click', function () {
      if (A.playing) { stopPlay(false); return; }
      startPlay(EXERCISES[state.pos]);
    });

    el.bpmSeg.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-bpm]');
      if (!b) return;
      state.bpm = parseInt(b.getAttribute('data-bpm'), 10);
      save();
      $$('button', el.bpmSeg).forEach(function (x) { x.className = x === b ? 'on' : ''; });
      var wasPlaying = A.playing;
      if (wasPlaying) stopPlay(true);
      idleStatus(EXERCISES[state.pos]);
      if (wasPlaying) startPlay(EXERCISES[state.pos]);
    });

    el.metroBtn.addEventListener('click', function () {
      state.metro = !state.metro;
      save();
      el.metroBtn.setAttribute('aria-pressed', state.metro ? 'true' : 'false');
      var wasPlaying = A.playing;
      if (wasPlaying) { stopPlay(true); startPlay(EXERCISES[state.pos]); }
    });

    el.repBtn.addEventListener('click', function () {
      var i = REPEAT_MODES.indexOf(state.repeat);
      state.repeat = REPEAT_MODES[(i + 1) % REPEAT_MODES.length];
      save();
      paintRepeat();
      if (state.repeat === 'off') paintCycle(false, 1);
      if (!A.playing && state.pos < EXERCISES.length) idleStatus(EXERCISES[state.pos]);
    });

    el.instChip.addEventListener('click', openInst);
    el.instClose.addEventListener('click', closeInst);
    el.instOk.addEventListener('click', closeInst);
    el.instSheet.addEventListener('click', function (e) { if (e.target === el.instSheet) closeInst(); });
    el.instList.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-inst]');
      if (b) setInst(b.getAttribute('data-inst'));
    });
    el.coverInst.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-inst]');
      if (b) setInst(b.getAttribute('data-inst'));
    });

    el.prevBtn.addEventListener('click', function () { go(state.pos - 1); });
    el.nextBtn.addEventListener('click', function () { go(state.pos + 1); });

    el.stages.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-stage]');
      if (!b) return;
      var st = parseInt(b.getAttribute('data-stage'), 10);
      for (var i = 0; i < EXERCISES.length; i++) {
        if (EXERCISES[i].stage === st) { go(i); return; }
      }
    });

    el.dots.addEventListener('click', function (e) {
      var d = e.target.closest('i[data-dot]');
      if (!d) return;
      go(parseInt(d.getAttribute('data-dot'), 10));
    });

    el.againBtn.addEventListener('click', function () { go(0); });
    el.doneCover.addEventListener('click', function () {
      el.practice.hidden = true; el.cover.hidden = false;
    });

    document.addEventListener('keydown', function (e) {
      if (!el.sheet.hidden) {
        if (e.key === 'Escape') closeGuide();
        return;
      }
      if (!el.instSheet.hidden) {
        if (e.key === 'Escape') closeInst();
        return;
      }
      if (el.practice.hidden) return;
      if (e.key === 'ArrowLeft') { go(state.pos - 1); }
      else if (e.key === 'ArrowRight') { go(state.pos + 1); }
      else if (e.key === ' ' && state.pos < EXERCISES.length) {
        e.preventDefault();
        if (A.playing) stopPlay(false); else startPlay(EXERCISES[state.pos]);
      }
    });

    /* 화면이 가려지면 소리 정지 */
    document.addEventListener('visibilitychange', function () {
      if (document.hidden && A.playing) stopPlay(true);
    });
  }

  /* ─────────── 8. 시작 ─────────── */
  function init() {
    load();
    ensureCtx(); /* 미리 만들어 두고, 첫 터치 때 resume */
    renderStages();
    renderDots();
    renderInstList();
    bind();
    /* 설정 반영 */
    $$('button', el.bpmSeg).forEach(function (b) {
      b.className = parseInt(b.getAttribute('data-bpm'), 10) === state.bpm ? 'on' : '';
    });
    el.metroBtn.setAttribute('aria-pressed', state.metro ? 'true' : 'false');
    paintRepeat();
    paintInst();
    el.posAll.textContent = String(TOTAL);
  }

  init();

  /* 검수용 노출 */
  window.__rb = {
    state: state, A: A, exercises: EXERCISES, stages: STAGES, insts: INSTS,
    curInst: curInst, trans: transOf, soundMidi: soundMidi, setInst: setInst,
    start: function () { return startPlay(EXERCISES[state.pos]); },
    stop: function () { stopPlay(true); },
    go: go,
    total: TOTAL,
    score: function () { return score; }
  };
})();
