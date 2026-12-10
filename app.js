/* ══════════════════════════════════════════════════════════════
   박자에 원수갚기 · 1~21과 전체
   원본: 『박자에 원수갚기』(김주현 지음, 142쪽) 6부 21과
   - 한 화면에 한 연습, ◀ 이전 / 다음 ▶ 으로 넘김
   - 4박 예비 카운트 → 음표는 색소폰 톤, 쉼표는 비움
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var DATA = window.RB_DATA;
  var LESSONS = DATA.lessons;

  var CHECKS = [
    { k: 'clap', label: '손뼉' },
    { k: 'count', label: '세기/노래' },
    { k: 'sax', label: '색소폰' }
  ];

  /* ── 악기 — 악보는 기보음 그대로, 소리는 실음(콘서트 피치) ── */
  var INSTS = [
    { id: 'soprano', name: '소프라노', key: 'B♭', tr: 2, read: '장2도 아래' },
    { id: 'alto', name: '알토', key: 'E♭', tr: 9, read: '장6도 아래' },
    { id: 'tenor', name: '테너', key: 'B♭', tr: 14, read: '장9도 아래' },
    { id: 'baritone', name: '바리톤', key: 'E♭', tr: 21, read: '장13도 아래' }
  ];
  var INST_BY_ID = {};
  INSTS.forEach(function (i) { INST_BY_ID[i.id] = i; });

  var MIDI0 = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  var G_TONE = 67;

  /* 온음계 단(E4=0) → 실제 음높이: E F G A B C D … 반음 간격 */
  var SEMI = [0, 1, 3, 5, 7, 8, 10];
  function stepToMidi(step) {
    var oct = Math.floor(step / 7);
    var idx = step - oct * 7;
    return 64 + SEMI[idx] + 12 * oct;
  }
  function midiOfName(n) { var m = /^([A-G])(-?\d)$/.exec(n); return MIDI0[m[1]] + (parseInt(m[2], 10) + 1) * 12; }

  /* ─────────── 화면 데이터 ─────────── */
  var pages = [];      /* [{lesson, stageI, itemI, stage, item, cells, systems}] */
  LESSONS.forEach(function (L, li) {
    L.stages.forEach(function (st, si) {
      st.items.forEach(function (it, ii) {
        var cells = [], idx = 0;
        it.measures.forEach(function (meas, m) {
          meas.forEach(function (c) {
            cells.push({ t: m * 4 + c.t, d: c.d, s: c.s, m: m, i: idx++ });
          });
        });
        var systems = [];
        pages.push({ lesson: L, li: li, stageI: si, itemI: ii, stage: st, item: it,
          cells: cells, systems: systems, total: it.measures.length * 4 });
      });
    });
  });

  /* ─────────── 화면 방향 · 단 나누기 ───────────
     세로: 한 단에 두 마디(음이 촘촘한 곡은 한 마디) — 지금처럼.
     가로: 한 단에 한 마디, 한 쪽(화면)에 두 단 — 1~2마디, 3~4마디… 로 딱 맞춰 넘긴다.
     방향이 바뀌면(폰을 돌리면) 그 자리에서 다시 나누어 그린다. */
  function isLand() { return window.innerWidth > window.innerHeight; }

  function buildSystems(p, wide) {
    var meas = p.item.measures;
    var dense = meas.some(function (m) { return m.length > 6; });
    var per = wide ? 1 : (dense ? 1 : 2);
    var out = [];
    for (var k = 0; k < meas.length; k += per) {
      var sc = [];
      for (var q = k; q < Math.min(k + per, meas.length); q++) {
        sc = sc.concat(p.cells.filter(function (c) { return c.m === q; }));
      }
      out.push({ cells: sc, first: k === 0, measures: Math.min(per, meas.length - k),
        measureNo: k + 1, index0: sc.length ? sc[0].i : 0 });
    }
    return out;
  }

  var LESSON_PAGES = {};   /* lesson no → [page index…] */
  pages.forEach(function (p, i) {
    if (!LESSON_PAGES[p.lesson.no]) LESSON_PAGES[p.lesson.no] = [];
    LESSON_PAGES[p.lesson.no].push(i);
  });

  /* ─────────── 저장 ─────────── */
  var SKEY = 'rhythmbook21.v1';
  var state = { bpm: 60, metro: true, repeat: 'off', inst: 'alto', checks: {}, pos: 0,
    lesson: 1, picker: false };

  var REPEAT_MODES = ['off', 'together', 'alternate'];

  function load() {
    try {
      var raw = localStorage.getItem(SKEY);
      if (!raw) return;
      var o = JSON.parse(raw) || {};
      if (o.bpm === 60 || o.bpm === 72) state.bpm = o.bpm;
      if (typeof o.metro === 'boolean') state.metro = o.metro;
      if (typeof o.repeat === 'string' && REPEAT_MODES.indexOf(o.repeat) >= 0) state.repeat = o.repeat;
      if (typeof o.inst === 'string' && INST_BY_ID[o.inst]) state.inst = o.inst;
      if (o.checks && typeof o.checks === 'object') state.checks = o.checks;
      if (typeof o.lesson === 'number' && LESSON_PAGES[o.lesson]) state.lesson = o.lesson;
      if (typeof o.pos === 'number' && o.pos >= 0 && o.pos < pages.length) state.pos = o.pos;
    } catch (e) { /* 무시 */ }
  }
  function save() {
    try {
      localStorage.setItem(SKEY, JSON.stringify({ bpm: state.bpm, metro: state.metro, repeat: state.repeat,
        inst: state.inst, checks: state.checks, lesson: state.lesson, pos: state.pos }));
    } catch (e) { /* 무시 */ }
  }

  /* ─────────── 도우미 ─────────── */
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function curInst() { return INST_BY_ID[state.inst] || INST_BY_ID.alto; }
  function curPage() { return pages[state.pos]; }
  function pageId(p) { return p.lesson.no + ':' + p.stageI + ':' + p.itemI; }

  /* ─────────── 오디오 ─────────── */
  var A = { ctx: null, master: null, playing: false, raf: 0, sched: [], t0: 0, step: 0.5,
    srcs: [], nodes: [], cycles: 0, endAt: 0, page: null, countIn: 4, lastI: -999 };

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
  function toneAt(midi, t, dur) {
    var ctx = A.ctx;
    var f = 440 * Math.pow(2, (midi - 69) / 12);
    var parts, peak;
    if (midi < 50) {
      parts = [[1, 0.40], [2, 0.50], [3, 0.40], [4, 0.28], [5, 0.18], [6, 0.12], [7, 0.08], [8, 0.05]];
      peak = 0.40;
    } else if (midi < 58) {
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

  /* 한 바퀴(곡 전체) 예약 — 교대 모드의 짝수 바퀴는 메트로놈만 */
  function scheduleCycle(startT) {
    var p = A.page, step = A.step, num = A.cycles + 1;
    var silent = (state.repeat === 'alternate') && (num % 2 === 0);
    var metroOn = silent ? true : state.metro;
    p.cells.forEach(function (c) {
      var t = startT + c.t * step;
      var dur = Math.max(0.05, c.d * step * 0.96);
      if (c.s != null && !silent) {
        toneAt(stepToMidi(c.s) - curInst().tr, t, dur);
      }
      A.sched.push({ i: c.i, t: t, c: num });
    });
    var beats = p.total;
    for (var b = 0; b < beats; b++) {
      if (metroOn) clickAt(startT + b * step, b % 4 === 0);
      A.sched.push({ i: -100 - b, t: startT + b * step, c: num });
    }
    A.endAt = startT + beats * step;
    A.cycles = num;
  }

  function startPlay(p) {
    var ctx = unlockAudio();
    if (!ctx) { setStatus('이 브라우저에서는 소리를 낼 수 없습니다'); return; }
    if (A.playing) stopPlay(true);
    A.page = p;
    A.step = 60 / state.bpm;
    A.lastI = -999;
    A.sched = [];
    A.cycles = 0;
    var t0 = ctx.currentTime + 0.22;
    A.t0 = t0;
    for (var k = 0; k < A.countIn; k++) clickAt(t0 + k * A.step, k === 0);
    var bodyStart = t0 + A.countIn * A.step;
    scheduleCycle(bodyStart);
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
    lastSys = null;
    if (el.scoreWrap) el.scoreWrap.scrollTo({ top: 0, behavior: 'smooth' });   /* 멈추면 첫 단부터 */
    if (!quiet) setStatus('멈췄습니다. 다시 들으려면 ▶');
  }

  function tick() {
    if (!A.playing) return;
    var now = A.ctx.currentTime;
    if (state.repeat !== 'off') {
      var guard = 0;
      while (A.endAt - now < 0.5 && guard++ < 8) scheduleCycle(A.endAt);
    }
    if (now >= A.endAt - 0.02) {
      stopPlay(true);
      setStatus('끝! 다시 들으려면 ▶');
      return;
    }
    var g = (now - A.t0) / A.step - A.countIn;   /* 박 단위, 곡 시작부터 */
    var p = A.page;
    if (state.repeat !== 'off' && p.total > 0) g = g % p.total;
    if (g < 0) {
      paintHighlight(-1, Math.floor(g) + A.countIn);
    } else {
      var idx = -1;
      for (var i = 0; i < p.cells.length; i++) {
        var c = p.cells[i];
        if (g + 0.001 >= c.t && g < c.t + c.d) { idx = c.i; break; }
      }
      if (idx < 0) {
        /* 쉼표 틈: 바로 앞 음 유지 */
        for (var j = p.cells.length - 1; j >= 0; j--) {
          if (p.cells[j].t <= g) { idx = p.cells[j].i; break; }
        }
      }
      paintHighlight(idx, Math.floor(g % 4));
    }
    if (state.repeat !== 'off' && p.total > 0) paintCycle(true, Math.floor(Math.max(0, g) / p.total) + 1);
    A.raf = requestAnimationFrame(tick);
  }

  /* ─────────── 화면 요소 ─────────── */
  var el = {};
  ['cover', 'practice', 'picker', 'coverStart', 'coverPicker', 'coverInfo', 'toCover', 'toPicker',
    'topLesson', 'posNow', 'posAll', 'stages', 'card', 'stageBadge', 'exNo', 'exTitle', 'exGuide',
    'checks', 'statusTxt', 'scoreWrap', 'exTip', 'playBtn', 'pbIco', 'pbTxt', 'bpmSeg', 'metroBtn',
    'repBtn', 'repIco', 'repLbl', 'prevBtn', 'nextBtn', 'dots', 'sheet', 'sheetClose', 'sheetOk',
    'lamps', 'mascot', 'instChip', 'instChipTxt', 'coverInst', 'instSheet', 'instList', 'instClose',
    'instOk', 'cycleBadge', 'pickerList', 'pickerClose', 'tempoLbl'
  ].forEach(function (id) { el[id] = document.getElementById(id); });

  /* ─────────── 표지 ─────────── */
  function renderCover() {
    var done = 0, total = pages.length;
    pages.forEach(function (p) { if (isDone(p)) done++; });
    el.coverInfo.textContent = '6부 · 21과 · 연습 ' + countKind('ex') + '개 · 응용곡 ' + countKind('song') +
      '곡' + (done ? ' · ' + done + '개 마침' : '');
  }
  function countKind(k) {
    var n = 0;
    pages.forEach(function (p) { if (p.item.kind === k) n++; });
    return n;
  }

  /* ─────────── 과 고르기 ─────────── */
  function renderPicker() {
    el.pickerList.innerHTML = DATA.parts.map(function (part) {
      var ls = part.lessons.map(function (no) {
        var L = LESSONS[no - 1];
        var pid = LESSON_PAGES[no];
        var made = pages.filter(function (p) { return p.lesson.no === no && isDone(p); }).length;
        var all = pages.filter(function (p) { return p.lesson.no === no; }).length;
        return '<li><button type="button" data-lesson="' + no + '"' + (no === state.lesson ? ' class="on"' : '') + '>' +
          '<span class="pl-no">' + no + '과</span>' +
          '<span class="pl-t"><b>' + esc(L.title) + '</b><em>' + esc(L.sub || '') + '</em></span>' +
          '<span class="pl-prog' + (made >= all && all ? ' done' : '') + '">' + made + '/' + all + '</span>' +
          '</button></li>';
      }).join('');
      return '<section class="pick-part"><h3><span>' + part.label + '</span> ' + esc(part.title) + '</h3>' +
        '<p class="pp-desc">' + esc(part.desc) + '</p><ul>' + ls + '</ul></section>';
    }).join('');
  }

  function openPicker() {
    renderPicker();
    el.picker.hidden = false;
    el.cover.hidden = true;
    el.practice.hidden = true;
  }

  /* ─────────── 연습 화면 ─────────── */
  function isDone(p) {
    var got = state.checks[pageId(p)] || {};
    return CHECKS.every(function (c) { return !!got[c.k]; });
  }

  function renderStages(p) {
    el.stages.innerHTML = p.lesson.stages.map(function (st, i) {
      var lab = st.label || ('단계 ' + (i + 1));
      var short = lab.replace(/\s*단계$/, '').replace(/\s*연주곡$/, '');
      return '<button type="button" data-stage="' + i + '" aria-label="' + esc(lab) + '">' +
        '<span class="st-full">' + esc(lab) + '</span><span class="st-short">' + esc(short) + '</span></button>';
    }).join('');
  }

  function renderDots(p) {
    var from = LESSON_PAGES[p.lesson.no][0];
    var cnt = LESSON_PAGES[p.lesson.no].length;
    var html = '';
    for (var i = 0; i < cnt; i++) html += '<i data-dot="' + (from + i) + '"></i>';
    el.dots.innerHTML = html;
  }

  function paintDots(p) {
    var from = LESSON_PAGES[p.lesson.no][0];
    $$('i', el.dots).forEach(function (d) {
      var i = parseInt(d.getAttribute('data-dot'), 10);
      d.className = i === state.pos ? 'on' : (i < state.pos ? 'done' : '');
    });
  }

  function paintStages(p) {
    $$('button', el.stages).forEach(function (b, i) {
      b.className = i === p.stageI ? 'on' : '';
      b.setAttribute('aria-current', i === p.stageI ? 'step' : 'false');
    });
  }

  function renderChecks(p) {
    var got = state.checks[pageId(p)] || {};
    el.checks.innerHTML = CHECKS.map(function (c) {
      var on = !!got[c.k];
      return '<li><button type="button" data-check="' + c.k + '" aria-pressed="' + on + '">' +
        '<span class="cb" aria-hidden="true">✓</span><span>' + esc(c.label) + '</span></button></li>';
    }).join('');
  }

  function paintChecks(p) {
    var got = state.checks[pageId(p)] || {};
    $$('button[data-check]', el.checks).forEach(function (b) {
      b.setAttribute('aria-pressed', got[getAttr(b)] ? 'true' : 'false');
    });
    function getAttr(b) { return b.getAttribute('data-check'); }
  }

  function setStatus(html) { el.statusTxt.innerHTML = html; }

  function idleStatus(p) {
    setStatus('▶ 를 누르면 <b>4박 예비</b> 뒤 ♩=' + state.bpm + '로 시작합니다');
  }

  var active = null;

  function render() {
    var p = curPage();
    active = p;
    var list = LESSON_PAGES[p.lesson.no];
    var at = list.indexOf(state.pos);
    el.topLesson.textContent = p.lesson.no + '과';
    el.posNow.textContent = String(at + 1);
    el.posAll.textContent = String(list.length);
    el.prevBtn.disabled = at <= 0;
    var last = at >= list.length - 1;
    el.nextBtn.innerHTML = last ? '다음 과 <span aria-hidden="true">▶</span>' : '다음 <span aria-hidden="true">▶</span>';
    el.nextBtn.disabled = false;

    el.stageBadge.textContent = p.stage.label || ('단계 ' + (p.stageI + 1));
    el.stageBadge.className = 'stage-badge' + (p.item.kind === 'song' ? ' res' : '');
    var no = p.item.no ? p.item.no + (p.item.sub ? ' · ' + p.item.sub : '') : (p.item.sub || '');
    el.exNo.textContent = no;
    el.exTitle.textContent = p.item.title;
    el.exGuide.textContent = p.item.guide || p.stage.desc || '';
    el.exTip.textContent = p.item.tip || p.stage.desc || '';
    el.exTip.hidden = !(p.item.tip || p.stage.desc);
    el.tempoLbl.textContent = p.item.tempo || '♩ = 60';

    renderChecks(p);
    paintChecks(p);
    renderSystems(p);
    renderDots(p);
    paintDots(p);
    renderStages(p);
    paintStages(p);
    setLamp(-1);
    idleStatus(p);
    paintPlay(false);
    paintCycle(false, 1);
    paintInst();
    el.card.scrollTop = 0;
    el.scoreWrap.scrollTop = 0;
    scoreFit();
    A.lastI = -999;
    queueFit();          /* 화면마다 내용 높이가 달라 — 한 화면에 맞추기를 다시 계산 */
  }

  function renderSystems(p) {
    var isSong = p.item.type === 'staff';
    var wide = isLand();
    var list = buildSystems(p, wide);
    p.systems = list;
    var nSys = list.length;
    var make = function (sys, fixedH, vw) {
      var base = sys.measureNo - 1;
      var mapped = sys.cells.map(function (c) {
        return { t: c.t - c.m * 4, dur: c.d, rest: c.s == null, step: c.s, m: c.m - base };
      });
      return RBScore.system(mapped, {
        type: isSong ? 'staff' : 'rhythm',
        wide: wide,
        vbW: wide ? vw : (isSong ? (nSys <= 1 ? 288 : (nSys === 2 ? 316 : 342)) : 342),
        first: sys.first, measures: sys.measures, measureNo: sys.measureNo,
        index0: sys.index0, melody: isSong, H: fixedH || 0,
        last: sys.measureNo + sys.measures - 1 === p.item.measures.length
      });
    };
    var svgs;
    if (wide) {
      /* 가로 — 같은 곡의 단 높이를 하나로 맞추고, 악보 칸의 가로·세로 비율에 맞춰 viewBox 폭을
         잡아 한 쪽에 두 단이 꽉 차면서 음표도 가장 크게 보이게 한다. */
      var drawn = list.map(function (sys) { return make(sys, 0, 520); });
      var hMax = 0;
      drawn.forEach(function (d) { hMax = Math.max(hMax, d.height || 0); });
      var bw = el.scoreWrap ? el.scoreWrap.clientWidth - 4 : 0;
      var bh = el.scoreWrap ? el.scoreWrap.clientHeight - 4 : 0;
      /* 한 쪽에 드는 단 수(한 마디짜리 곡은 한 단이 쪽을 다 쓴다) */
      var nPer = Math.max(1, Math.min(2, list.length));
      var hEach = bh > 40 ? (bh - 5 * (nPer - 1)) / nPer : 0;
      var vw = (bw > 80 && hEach > 20 && hMax) ? Math.round(hMax * bw / hEach) : 520;
      vw = Math.max(300, Math.min(1100, vw));
      svgs = list.map(function (sys) { return make(sys, hMax, vw).svg; });
    } else {
      svgs = list.map(function (sys) { return make(sys, 0, 0).svg; });
    }
    var html;
    if (wide) {
      /* 가로 — 두 단을 한 쪽으로 묶어 쪽 단위로 넘긴다(어중간하게 잘려 걸치지 않게) */
      html = '';
      for (var i = 0; i < svgs.length; i += 2) {
        html += '<div class="score-page">' + svgs[i] + (svgs[i + 1] || '') + '</div>';
      }
    } else {
      html = svgs.join('');
    }
    var note = (p.lesson.memo || (p.lesson.intro || []).join(' ')) || '';
    var steps = p.systems.length <= 2
      ? '<p class="practice-steps"><b>이 순서로</b> 발로 박 밟으며 숫자 세기 → 손뼉 → 색소폰</p>' : '';
    el.scoreWrap.innerHTML = '<div class="score-inner">' + html +
      (note ? '<p class="score-note">' + esc(note) + '</p>' : '') + steps + '</div>' +
      '<span class="cycle-badge" id="cycleBadge" hidden></span>';
    el.cycleBadge = document.getElementById('cycleBadge');
    lastSys = null;
    scoreFit();
    /* 칸의 가로·세로 비율과 악보 비율이 어긋나 한 쪽이 덜 차면(글자 크게·화면 회전 등으로
       칸 높이가 나중에 바뀌면) 한 번만 다시 그려 꽉 차게 맞춘다. */
    if (wide && !p._refit && el.scoreWrap) {
      var bh2 = el.scoreWrap.clientHeight - 4;
      var pgs0 = $$('.score-page', el.scoreWrap);
      if (bh2 > 80 && pgs0.length) {
        var hsum = 0;
        $$('svg.sys', pgs0[0]).forEach(function (x) { hsum += x.getBoundingClientRect().height; });
        if (hsum < bh2 * 0.9) { p._refit = 1; renderSystems(p); p._refit = 0; return; }
      }
    }
  }

  function go(pos) {
    if (pos < 0) return;
    if (pos >= pages.length) return;
    if (A.playing) stopPlay(true);
    state.pos = pos;
    state.lesson = pages[pos].lesson.no;
    save();
    renderCover();
    render();
  }

  function goLesson(no) {
    var list = LESSON_PAGES[no];
    if (!list) return;
    state.lesson = no;
    /* 그 과에서 마지막으로 본 곳이 있으면 그 자리에서 */
    var start = list[0];
    if (pages[state.pos] && pages[state.pos].lesson.no === no) start = state.pos;
    el.picker.hidden = true;
    el.cover.hidden = true;
    el.practice.hidden = false;
    go(start);
  }

  function nextPage() {
    var p = curPage();
    var list = LESSON_PAGES[p.lesson.no];
    var at = list.indexOf(state.pos);
    if (at < list.length - 1) { go(state.pos + 1); return; }
    var no = p.lesson.no + 1;
    if (LESSON_PAGES[no]) { go(LESSON_PAGES[no][0]); }
  }

  /* ─────────── 그림/소리 표시 ─────────── */
  function paintPlay(on) {
    el.playBtn.className = 'play-btn' + (on ? ' on' : '');
    el.pbIco.textContent = on ? '■' : '▶';
    el.pbTxt.textContent = on ? '멈춤' : '듣기';
    el.playBtn.setAttribute('aria-label', on ? '멈춤' : '듣기');
    el.playBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
  }
  function paintRepeat() {
    var m = state.repeat;
    el.repBtn.setAttribute('data-mode', m);
    el.repBtn.setAttribute('aria-pressed', m === 'off' ? 'false' : 'true');
    el.repBtn.setAttribute('aria-label', '반복: ' + (m === 'off' ? '끔' : (m === 'together' ? '같이 반복' : '교대 반복')));
    el.repIco.textContent = m === 'alternate' ? '🥁' : (m === 'together' ? '🎵' : '🔁');
    el.repLbl.textContent = m === 'alternate' ? '교대' : (m === 'together' ? '같이' : '반복');
  }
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
    if (el.instChipTxt) el.instChipTxt.textContent = it.name + ' ' + it.key;
    if (el.coverInst) {
      $$('button[data-inst]', el.coverInst).forEach(function (b) {
        var on = b.getAttribute('data-inst') === it.id;
        b.className = on ? 'on' : '';
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
    if (el.instList) {
      $$('button[data-inst]', el.instList).forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-inst') === it.id ? 'true' : 'false');
      });
    }
  }
  function renderInstList() {
    el.instList.innerHTML = INSTS.map(function (i) {
      return '<li><button type="button" data-inst="' + i.id + '" aria-pressed="false">' +
        '<span class="il-name">' + i.name + '</span>' +
        '<span class="il-key">' + i.key + '</span>' +
        '<span class="il-sub">' + i.read + '</span>' +
        '<span class="il-check" aria-hidden="true">✓</span></button></li>';
    }).join('');
  }
  function setInst(id) {
    if (!INST_BY_ID[id] || state.inst === id) { paintInst(); return; }
    state.inst = id;
    save();
    paintInst();
    if (A.playing) { var p = A.page; stopPlay(true); startPlay(p); }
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
    void el.mascot.offsetWidth;
    el.mascot.classList.add('bop');
  }
  function paintHighlight(idx, countLamp) {
    if (idx === A.lastI && countLamp == null) return;
    A.lastI = idx;
    var wrap = el.scoreWrap;
    $$('.beat.on', wrap).forEach(function (b) { b.classList.remove('on'); });
    if (idx < 0) {
      if (countLamp != null && A.playing) setLamp(countLamp);
      else setLamp(-1);
      if (countLamp != null && countLamp >= 0) setStatus('예비 <span class="cnt">' + (countLamp + 1) + '</span>');
      return;
    }
    var target = wrap.querySelector('.beat[data-i="' + idx + '"]');
    if (target) {
      target.classList.add('on');
      var sys = target.closest('svg');
      if (sys) scrollToSys(sys);
    }
    if (countLamp != null && countLamp >= 0) setLamp(countLamp);
    bop();
    var p = curPage();
    var c = p.cells[idx];
    if (!c) return;
    var m = Math.floor(c.t / 4) + 1;
    var b = ((c.t % 4) + 1);
    var what = c.s == null ? '쉼' : (p.item.type === 'staff' ? RBScore.solfaOf(c.s) : '따 안');
    setStatus('마디 <span class="cnt">' + m + '</span> · 박 <span class="cnt">' +
      (Math.floor(b) + (b - Math.floor(b) > 0.1 ? '·' + (b - Math.floor(b) > 0.6 ? '렛' : (b - Math.floor(b) > 0.4 ? '&' : '트')) : '')) +
      '</span> · <b>' + what + '</b>');
  }
  var lastSys = null;
  /* 연주가 다음 단(시스템)으로 넘어가면 지금 단을 악보 칸 가운데로 부드럽게 따라간다.
     손으로 밀어 볼 필요 없이 재생만 하면 화면이 악보를 따라온다. */
  function scrollToSys(svg) {
    if (lastSys === svg) return;
    lastSys = svg;
    var box = el.scoreWrap;
    /* SVG 에는 offsetTop·offsetHeight 가 없다 — 칸 기준 상자로 자리를 잰다.
       (zoom 이 걸려 있으면 상자 값은 확대된 값이라 zoom 배율로 되돌린다)
       가로에서는 지금 단을 품은 쪽(두 단)을 통째로 맞춘다. */
    var page = svg.closest ? svg.closest('.score-page') : null;
    var target = page || svg;
    var br = box.getBoundingClientRect();
    var sr = target.getBoundingClientRect();
    var k = (box.offsetHeight && br.height ? br.height / box.offsetHeight : 1) || 1;
    var offTop = (sr.top - br.top) / k + box.scrollTop;   /* 칸 내용 안에서의 윗자리 */
    var sh = sr.height / k;
    /* 지금 단(가로는 쪽)이 이미 다 보이면 건드리지 않는다 */
    if (offTop >= box.scrollTop - 1 && offTop + sh <= box.scrollTop + box.clientHeight + 1) return;
    /* 단(쪽) 첫머리에 맞춘다 — 앞 단이나 다음 단이 화면에 반쯤 걸쳐 보이지 않게. */
    box.scrollTo({ top: Math.max(0, offTop), behavior: 'smooth' });
  }

  /* 악보를 악보 칸에 맞춰 크게 그린다.
     · 폭은 칸을 꽉 채우고, 한 단이 칸보다 세로로 길면(가로 화면의 다단 오선보) 높이에 맞춰 폭만 줄인다.
     · 한 단이 칸을 거의 다 채우면 다음 단이 반쯤 잘려 보이지 않게 쪽을 나눠 단마다 맞춘다.
     · 재생하면 scrollToSys() 가 지금 연주하는 단으로 저절로 따라간다(손으로 밀 필요 없음). */
  function scoreFit() {
    var box = el.scoreWrap;
    if (!box) return;
    var availW = Math.max(0, box.clientWidth - 4);
    var availH = Math.max(0, box.clientHeight - 4);
    var pages = $$('.score-page', box);
    if (pages.length) {
      /* 가로 — 한 쪽(두 단)에 들어가는 높이를 먼저 정하고, 그 높이에 맞는 폭을 모든 단에
         같은 값으로 준다(단마다 크기가 달라지면 눈이 피곤하다). */
      var w = availW;
      pages.forEach(function (pg) {
        var list = $$('svg.sys', pg);
        var n = list.length || 1;
        var hEach = (availH - 5 * (n - 1)) / n;
        list.forEach(function (svg) {
          var vb = svg.viewBox && svg.viewBox.baseVal;
          if (!vb || !vb.width || !vb.height) return;
          w = Math.min(w, hEach * vb.width / vb.height);
        });
      });
      w = Math.max(60, Math.floor(Math.min(w, availW)));
      $$('svg.sys', box).forEach(function (svg) {
        svg.style.width = w + 'px';
        svg.style.maxWidth = 'none';
        svg.style.marginBottom = '';
      });
      return;
    }
    var svgs = $$('svg.sys', box);
    var info = [];
    svgs.forEach(function (svg) {
      svg.style.width = '';
      svg.style.maxWidth = '';
      svg.style.marginBottom = '';
      var vb = svg.viewBox && svg.viewBox.baseVal;
      if (!vb || !vb.width || !vb.height || !availW) return;
      var w = availW;
      var h = availW * vb.height / vb.width;
      if (availH && h > availH) {                      /* 한 단이 칸보다 길면 칸 높이에 맞춤 */
        w = Math.floor(availH * vb.width / vb.height);
        h = w * vb.height / vb.width;
      }
      if (w < availW) svg.style.width = w + 'px';
      info.push({ svg: svg, h: h });
    });
    if (!info.length || !availH) return;
    var sum0 = 0;
    info.forEach(function (o) { sum0 += o.h; });
    if (sum0 <= availH - 2) return;                    /* 다 들어가면 그대로 */
    /* 세로에서 다 안 들어갈 때는 한 화면에 꼭 N단씩 — 남는 자리를 단 아래 여백으로 나눠
       넣어 재생이 단을 넘길 때 앞뒤 단이 반쯤 걸쳐 보이지 않게 한다. */
    var per = Math.max(1, Math.floor(availH / info[0].h));
    for (var gi = 0; gi < info.length; gi += per) {
      var grp = info.slice(gi, gi + per), sum = 0;
      grp.forEach(function (o) { sum += o.h; });
      var m = Math.max(0, (availH - sum) / grp.length);
      if (m > 1) grp.forEach(function (o) { o.svg.style.marginBottom = Math.round(m) + 'px'; });
    }
  }

  /* ─────────── 시트 ─────────── */
  function openSheet(which) {
    if (which === 'guide') { el.sheet.hidden = false; el.sheetClose.focus(); }
    else { el.instSheet.hidden = false; el.instClose.focus(); }
    document.body.classList.add('sheet-open');
  }
  function closeSheet(which) {
    if (which === 'guide') { el.sheet.hidden = true; el.openGuide && el.openGuide.focus(); }
    else { el.instSheet.hidden = true; el.instChip.focus(); }
    document.body.classList.remove('sheet-open');
  }

  /* ─────────── 한 화면에 맞추기 ───────────
     삼성 인터넷처럼 글자를 크게 키우는 브라우저에서는 표지·연습 화면이
     화면 아래로 넘친다. 넘칠 때만 곁다리 요소를 접어(.tight → .tighter)
     스크롤 없이 한 화면에 다 들어오게 한다. */
  function fitOne(box, minK, enough) {
    if (!box || box.hidden) return;
    box.classList.remove('tight', 'tighter');
    box.style.zoom = '';
    var over = function () {
      if (box.scrollHeight > box.clientHeight + 1) return true;
      /* 카드는 넘치지 않아도 속 내용(카드 머리·조작 단추)이 카드 밖으로 밀려날 수 있다 */
      var card = box.querySelector('.card');
      return !!(card && card.scrollHeight > card.clientHeight + 1);
    };
    var ok = function () {
      return !over() && (!enough || enough());
    };
    if (ok()) return;
    box.classList.add('tight');
    if (ok()) return;
    box.classList.add('tighter');
    if (ok()) return;
    var card = box.querySelector('.card');
    var k = box.clientHeight / Math.max(1, box.scrollHeight);
    if (card && card.scrollHeight > card.clientHeight) k = Math.min(k, card.clientHeight / card.scrollHeight);
    k = Math.max(minK, Math.min(k, 1));
    if (k < 0.999) box.style.zoom = k.toFixed(3);
    scoreFit();
  }
  /* 악보 칸이 악보를 다 보여 줄 만큼 넉넉한가 — 모자라면 곁다리 줄을 접어 자리를 되찾는다 */
  function scoreEnough() {
    var sw = el.scoreWrap;
    if (!sw) return true;
    var need = 0, list = sw.querySelectorAll('svg.sys');
    for (var i = 0; i < list.length; i++) need += list[i].getBoundingClientRect().height;
    /* 악보가 한 화면에 다 들어갈 만큼(≤360px)이면 그만큼 자리를 내주고,
       그보다 길면 최소 300px 은 늘 확보한다 — 악보가 화면의 주인공이 되게. */
    var want = need + 2 <= 360 ? need + 2 : 300;
    want = Math.min(390, Math.max(72, want));
    return sw.getBoundingClientRect().height >= want;
  }
  var fitRaf = 0;
  var wasLand = null;
  /* 화면 방향이 바뀌면 단 나누기부터 다시 — 가로는 한 마디씩 두 줄, 세로는 두 마디씩 */
  function onResize() {
    var land = isLand();
    if (wasLand === null) wasLand = land;
    else if (land !== wasLand) {
      wasLand = land;
      if (el.practice && !el.practice.hidden && active) {
        var keep = state.pos;
        renderSystems(active);
        state.pos = keep;
        el.scoreWrap.scrollTop = 0;
        lastSys = null;
      }
    }
    queueFit();
  }
  function fitScreens() {
    fitRaf = 0;
    var portrait = window.innerHeight >= window.innerWidth;   /* 가로 화면은 전용 배치가 따로 있다 */
    fitOne(el.cover, 0.74, null);
    if (portrait) fitOne(el.practice, 0.74, scoreEnough);
    else { el.practice.classList.remove('tight', 'tighter'); el.practice.style.zoom = ''; }
    scoreFit();
  }
  function queueFit() {
    if (fitRaf) return;
    fitRaf = requestAnimationFrame(function () { fitScreens(); });
  }

  /* ─────────── 이벤트 ─────────── */
  function bind() {
    var openGuide = $('[aria-label="읽는 법"]') || $('#openGuide');
    el.openGuide = openGuide;

    el.coverStart.addEventListener('click', function () {
      warmUpAudio();
      el.cover.hidden = true;
      el.picker.hidden = true;
      el.practice.hidden = false;
      queueFit();
      var no = state.lesson || 1;
      var list = LESSON_PAGES[no];
      var start = list.indexOf(state.pos) >= 0 ? state.pos : list[0];
      go(start);
    });
    el.coverPicker.addEventListener('click', function () {
      warmUpAudio();
      openPicker();
    });
    el.pickerClose.addEventListener('click', function () {
      el.picker.hidden = true;
      el.cover.hidden = false;
      renderCover();
      queueFit();
    });
    el.pickerList.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-lesson]');
      if (!b) return;
      warmUpAudio();
      goLesson(parseInt(b.getAttribute('data-lesson'), 10));
    });

    el.toCover.addEventListener('click', function () {
      if (A.playing) stopPlay(true);
      el.practice.hidden = true;
      el.cover.hidden = false;
      renderCover();
      queueFit();
    });
    el.toPicker.addEventListener('click', function () {
      if (A.playing) stopPlay(true);
      el.practice.hidden = true;
      openPicker();
    });

    el.openGuide.addEventListener('click', function () { openSheet('guide'); });
    el.sheetClose.addEventListener('click', function () { closeSheet('guide'); });
    el.sheetOk.addEventListener('click', function () { closeSheet('guide'); });
    el.sheet.addEventListener('click', function (e) { if (e.target === el.sheet) closeSheet('guide'); });
    el.instChip.addEventListener('click', function () { openSheet('inst'); });
    el.instClose.addEventListener('click', function () { closeSheet('inst'); });
    el.instOk.addEventListener('click', function () { closeSheet('inst'); });
    el.instSheet.addEventListener('click', function (e) { if (e.target === el.instSheet) closeSheet('inst'); });
    el.instList.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-inst]');
      if (b) setInst(b.getAttribute('data-inst'));
    });
    el.coverInst.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-inst]');
      if (b) setInst(b.getAttribute('data-inst'));
    });

    el.checks.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-check]');
      if (!b) return;
      var p = curPage();
      var id = pageId(p);
      var got = state.checks[id] || (state.checks[id] = {});
      var k = b.getAttribute('data-check');
      got[k] = !got[k];
      save();
      paintChecks(p);
      renderCover();
    });

    el.playBtn.addEventListener('click', function () {
      if (A.playing) { stopPlay(false); return; }
      startPlay(curPage());
    });

    el.bpmSeg.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-bpm]');
      if (!b) return;
      state.bpm = parseInt(b.getAttribute('data-bpm'), 10);
      save();
      $$('button', el.bpmSeg).forEach(function (x) { x.className = x === b ? 'on' : ''; });
      var was = A.playing, p = curPage();
      if (was) stopPlay(true);
      idleStatus(p);
      if (was) startPlay(p);
    });

    el.metroBtn.addEventListener('click', function () {
      state.metro = !state.metro;
      save();
      el.metroBtn.setAttribute('aria-pressed', state.metro ? 'true' : 'false');
      if (A.playing) { var p = A.page; stopPlay(true); startPlay(p); }
    });

    el.repBtn.addEventListener('click', function () {
      var i = REPEAT_MODES.indexOf(state.repeat);
      state.repeat = REPEAT_MODES[(i + 1) % REPEAT_MODES.length];
      save();
      paintRepeat();
      if (state.repeat === 'off') paintCycle(false, 1);
      if (!A.playing) idleStatus(curPage());
    });

    el.prevBtn.addEventListener('click', function () { go(state.pos - 1); });
    el.nextBtn.addEventListener('click', nextPage);

    el.stages.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-stage]');
      if (!b) return;
      var si = parseInt(b.getAttribute('data-stage'), 10);
      var p = curPage();
      var list = LESSON_PAGES[p.lesson.no];
      for (var i = 0; i < list.length; i++) {
        if (pages[list[i]].stageI === si) { go(list[i]); return; }
      }
    });

    el.dots.addEventListener('click', function (e) {
      var d = e.target.closest('i[data-dot]');
      if (!d) return;
      go(parseInt(d.getAttribute('data-dot'), 10));
    });

    document.addEventListener('keydown', function (e) {
      if (!el.sheet.hidden || !el.instSheet.hidden) {
        if (e.key === 'Escape') { closeSheet('guide'); closeSheet('inst'); }
        return;
      }
      if (!el.picker.hidden) {
        if (e.key === 'Escape') { el.picker.hidden = true; el.cover.hidden = false; renderCover(); }
        return;
      }
      if (el.practice.hidden) return;
      if (e.key === 'ArrowLeft') go(state.pos - 1);
      else if (e.key === 'ArrowRight') nextPage();
      else if (e.key === ' ') { e.preventDefault(); if (A.playing) stopPlay(false); else startPlay(curPage()); }
    });

    document.addEventListener('visibilitychange', function () {
      if (document.hidden && A.playing) stopPlay(true);
    });

    window.addEventListener('resize', onResize);
    window.addEventListener('orientationchange', function () { setTimeout(onResize, 120); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(queueFit);
  }

  function init() {
    load();
    ensureCtx();
    wasLand = isLand();
    renderInstList();
    bind();
    $$('button', el.bpmSeg).forEach(function (b) {
      b.className = parseInt(b.getAttribute('data-bpm'), 10) === state.bpm ? 'on' : '';
    });
    el.metroBtn.setAttribute('aria-pressed', state.metro ? 'true' : 'false');
    paintRepeat();
    paintInst();
    renderCover();
    queueFit();
    setTimeout(queueFit, 300);          /* 글꼴이 늦게 앉는 경우 한 번 더 */
  }

  init();

  /* 검수용 노출 */
  window.__rb = {
    state: state, A: A, pages: pages, lessons: LESSONS, data: DATA,
    go: go, goLesson: goLesson, start: function () { return startPlay(curPage()); },
    stop: function () { stopPlay(true); }, score: RBScore, cur: curPage,
    setInst: setInst, isDone: isDone, pageId: pageId,
    stepToMidi: stepToMidi, soundMidi: function (step) { return stepToMidi(step) - curInst().tr; },
    /* 검수용 — 재생 중 하이라이트가 단을 넘어갈 때의 자동 추적을 흉내 낸다 */
    follow: function (i) { paintHighlight(i); return el.scoreWrap.scrollTop; },
    scoreFit: scoreFit,
    systemOf: function (i) {
      var b = el.scoreWrap.querySelector('.beat[data-i="' + i + '"]');
      var s = b && b.closest('svg');
      return s ? Array.prototype.indexOf.call(el.scoreWrap.querySelectorAll('svg.sys'), s) : -1;
    }
  };
})();
