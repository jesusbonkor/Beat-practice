#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""레이아웃·동작 검수 (Playwright)

- 280×560(삼성 인터넷 좁은 화면) · 320/360/390 세로 · 760×360 · 385×162 · 500×235
  가로 · 1280×800 에서 문서 가로 넘침, 단추 잘림, 악보 가로 넘침, JS 오류가 없는지
- 280×560 과 385×162·500×235 는 글자를 1.35배로 키운 경우(삼성 인터넷 '글자 크게')도 본다
- 표지: 제목이 한 줄인지, 시작 단추·악기 고르기가 화면 안에 다 들어오는지
- 21과 전체(181화면)를 돌며 카드 안 요소가 카드 밖으로 나가지 않는지
- 21과 전체(181화면·774시스템) 악보 조판 검사
  (a) 단선 리듬보의 마디줄·겹세로줄이 그은 줄(lineY) 가운데에 걸치는지
  (b) 마디줄·겹세로줄이 음표머리·기둥·점·갈고리·쉼표·덧줄과 하나도 겹치지 않는지
  (c) 4/4·오른괄호(clef)가 음표와 겹치지 않는지, 박자표 숫자의 잉크가 제 줄에 앉는지
      (위 숫자 잉크 가운데 = 4번째 줄, 아래 숫자 잉크 가운데 = 2번째 줄, 경계 = 가운데 줄,
       단선 리듬보는 그은 줄을 가운데 두고 위아래 대칭 — 2026-12-11j 목사님 지시.
       굵기는 화면의 CSS(.sf-time)에서 읽어 잰다 — 2026-12-11k 에서 800 → 600 으로 바뀜)
  (d) 기둥·갈고리·빔이 글자와 겹치지 않는지
  (e) 기둥·갈고리·빔·글자가 악보 밖으로 나가지 않는지
  (f) 오선 음표 머리가 한 칸(0.98 s) 안에 들어가 줄을 덮지 않는지
  (g) 단선 리듬보 음표 머리가 오선 머리보다 확실히 크고(1.15 s 이상),
      마디줄·글자와 겹치지 않는지
  (h) 점(점음표·점쉼표)이 한눈에 보이는 크기이고 줄·머리·기둥과 겹치지 않는지
      — 회전한 타원 머리는 getBoundingClientRect 가 실제보다 20% 큰 상자를 주므로
        점과의 거리는 타원 식으로 정확히 잰다(2026-12-11g)
  (i) 8분·16분·셋잇단 8분값 음표마다 갈고리(꼬리)가 있거나 빔에 묶여 있는지
      — 점4분음표 뒤의 8분음표가 4분음표처럼 보이던 실수를 막는 검사
  (j) 빔이 묶인 음표의 기둥 끝에 정확히 닿는지(빔이 뜨거나 기둥이 모자라지 않는지)
- 표지·연습 화면이 280×480·360×510(글자 1.5배 포함)에서 스크롤 없이
  한 화면에 다 들어오는지, 악기 이름이 잘리지 않는지
- 21과 181화면 전수 — 응용 연주곡 카드 머리(부제가 한 글자씩 세로로 꺾이지 않는지),
  조작 단추가 카드 밖으로 밀리거나 이전/다음과 겹치지 않는지,
  단계 탭이 한 줄에 다 들어오는지(세로 360×740·가로 760×360, 글자 1.45배 포함)
- 다단 악보 — '밀어 보세요' 배지 없이 악보가 칸을 꽉 채워 크게 그려지는지,
  재생 중 지금 연주하는 단으로 악보가 저절로 따라오는지
- 세로·가로 할 것 없이 악보 칸에는 언제나 딱 두 단(1단·2단) — 1단만 보이고 아래가
  텅 비는 일이 없는지(181화면 전수), 단을 넘기면 지금 단 + 다음 단이 함께 보이는지
  (2026-12-11 목사님 지시: "악보는 다음 줄이 미리 표시되어야 연주할 수 있다")
- 기둥 방향 — 가운데 줄(step 4, '시') 아래는 위로·위는 아래로 (181화면 전수, 셋잇단 제외).
  예전 기준(step 3)이 한 칸 어긋나 '라'의 기둥이 아래로 내려가던 것을 잡는다.
- 아주 좁은 화면(190·197·210·240·288px, 360×640 글자1.45배) — 상단 '과 · 번호 / 전체'가
  잘리거나 악기 단추에 가려지지 않는지, 조작 네 단추(듣기·반복·60|72·메트로놈)가 같은 높이이고
  글자가 잘리지 않는지, 악보 칸이 화면의 55% 이상인지
- 이전/다음·단계 이동·과 이동·체크 저장·새로고침 뒤 복원
"""
import os, sys, json
from playwright.sync_api import sync_playwright

BASE = os.environ.get('BASE', 'file:///workspace/work/beat-practice-web/index.html')
CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libroot/usr/lib/x86_64-linux-gnu:/workspace/.libroot/lib/x86_64-linux-gnu')  # 헤드리스 크롬 라이브러리
fails, notes = [], []


def check(tag, ok, msg=''):
    notes.append(('OK  ' if ok else '!!  ') + '[%s] %s' % (tag, msg))
    if not ok:
        fails.append('%s: %s' % (tag, msg))


ZOOM = """(z) => {
  /* 글자를 '한 번만' z 배로 — 실제 삼성 인터넷 '글자 크게'는 저마다의 글자 크기를
     한 번 곱한다. 문서 순서로 하나씩 곱하면 부모에서 커진 값이 자식에 또 곱해져
     (깊이만큼 배로 커지는) 실제와 다른 화면이 된다. */
  const all = [...document.querySelectorAll('*')].map(el => [el, parseFloat(getComputedStyle(el).fontSize)]);
  all.forEach(([el, f]) => { if (f) el.style.fontSize = (f * z).toFixed(2) + 'px'; });
}"""

ENGRAVE = r"""
() => {
  const pages = window.__rb.pages;
  const bad = { centre: [], span: [], overlap: [], mark: [], inkText: [], clip: [], head: [], headBar: [], headText: [], dot: [], dotOverlap: [], dotLine: [], flag: [], beamGap: [], stemDir: [], ts: [] };
  const TOL = 0.05;
  const sw = el => {
    const cs = getComputedStyle(el);
    return cs.stroke && cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) : 0;
  };
  let systems = 0, heads = 0, svgDots = 0;
  for (let n = 0; n < pages.length; n++) {
    window.__rb.go(n);
    /* 기둥 방향을 맞춰 볼 음높이 — 가운데 줄(step 4, '시')이 기준.
       그 아래('라'·'솔' …)는 위로, 가운데 줄 이상은 아래로 서야 한다(2026-12-11 목사님 지적). */
    const pgv = window.__rb.cur();
    const st0 = pgv.systems && pgv.systems.length ? pgv.systems[0].index0 : 0;
    const stepOf = {};
    (pgv.cells || []).forEach((c, i) => { if (c.s != null) stepOf[st0 + i] = c.s; });
    const svgs = document.querySelectorAll('#scoreWrap svg.sys');
    svgs.forEach((svg, si) => {
      const vb = svg.viewBox.baseVal;
      const sr = svg.getBoundingClientRect();
      /* SVG 는 칸 높이에 맞춰 viewBox 를 가운데 놓는다(preserveAspectRatio) —
         글자가 그려지는 실제 시작자리를 되짚어야 좌표가 맞는다 */
      const k = Math.min(sr.width / vb.width, sr.height / vb.height);
      if (!k) return;
      const cw = vb.width * k, ch = vb.height * k;
      const ox = sr.left + (sr.width - cw) / 2, oy = sr.top + (sr.height - ch) / 2;
      systems++;
      const box = el => {
        const r = el.getBoundingClientRect();
        const h = sw(el) / 2;
        return { x0: (r.left - ox) / k - h, y0: (r.top - oy) / k - h,
                 x1: (r.right - ox) / k + h, y1: (r.bottom - oy) / k + h };
      };
      /* 머리 하나의 그려진 크기·중심 — 타원(채운 머리·2분 고리)은 rx·ry·기울기로,
         온음표는 getBBox 로 잰다. getBBox 는 요소 자신의 transform 을 빼고 주므로 직접 계산한다. */
      const geomOf = el => {
        let rx, ry, cx, cy, th = 0;
        const tf = el.transform.baseVal.consolidate();
        if (tf) th = Math.atan2(tf.matrix.b, tf.matrix.a);
        const cls = el.getAttribute('class') || '';
        if (el.tagName.toLowerCase() === 'ellipse') {
          rx = +el.getAttribute('rx'); ry = +el.getAttribute('ry');
          cx = +el.getAttribute('cx'); cy = +el.getAttribute('cy');
        } else if (cls === 'nhh') {
          const mm = el.getAttribute('d').match(/M(-?[\d.]+) [^A]*A([\d.]+) ([\d.]+)/);
          rx = Math.abs(+mm[1]); ry = +mm[3];
          cx = tf.matrix.e; cy = tf.matrix.f;
        } else {
          const bb = el.getBBox();
          rx = bb.width / 2; ry = bb.height / 2;
          cx = bb.x + rx + (tf ? tf.matrix.e : 0); cy = bb.y + ry + (tf ? tf.matrix.f : 0); th = 0;
        }
        const c = Math.cos(th), s2 = Math.sin(th);
        return {
          cx: cx, cy: cy,
          w: 2 * Math.sqrt(rx * rx * c * c + ry * ry * s2 * s2),
          h: 2 * Math.sqrt(rx * rx * s2 * s2 + ry * ry * c * c)
        };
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
      /* (k) 박자표 숫자의 잉크 자리 — 글자 상자(getBoundingClientRect)는 글꼴의 위아래
         여백까지 포함해 실제 잉크와 다르므로, 지금 글꼴에서 그 숫자의 잉크가 기준선
         위·아래로 뻗은 길이를 캔버스로 재어 잉크의 가운데를 구해 줄과 맞춰 본다. */
      const tsEls = [...svg.querySelectorAll('.sf-time')];
      if (tsEls.length === 2) {
        const cvx = document.createElement('canvas').getContext('2d');
        const ysL = lines.map(l => +l.getAttribute('y1')).sort((a, b) => a - b);
        const sTs = parseFloat(svg.dataset.s || 0) || 8.2;
        const inkOf = t => {
          const fs = +t.getAttribute('font-size');
          /* 굵기는 CSS 에서 온 값 그대로 재야 한다(2026-12-11k 에서 800 → 600 으로
             바뀌어도 검사가 같은 글꼴로 재도록). */
          const w = (window.getComputedStyle(t).fontWeight || '600').trim();
          cvx.font = w + ' 100px "Pretendard","Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",system-ui,sans-serif';
          const m = cvx.measureText(t.textContent);
          /* 잉크가 기준선 아래로 안 내려오는 숫자(4·7 등)는 descent 가 0 이다 —
             0 을 대략값으로 바꾸지 않도록 null 만 대비한다. */
          const a = (m.actualBoundingBoxAscent == null ? 72 : m.actualBoundingBoxAscent) / 100;
          const d = (m.actualBoundingBoxDescent == null ? 2 : m.actualBoundingBoxDescent) / 100;
          const y = +t.getAttribute('y');
          return { top: y - a * fs, bot: y + d * fs, c: y - (a - d) / 2 * fs };
        };
        const iu = inkOf(tsEls[0]), id = inkOf(tsEls[1]);
        const tol = 0.12 * sTs;
        if (ysL.length === 5) {                      /* 오선 — 위 숫자는 5~3번째 줄, 아래는 3~1번째 줄 */
          if (Math.abs(iu.c - ysL[1]) > tol) bad.ts.push([tag, '위 숫자 중심', +(iu.c - ysL[1]).toFixed(2), ysL[1]]);
          if (Math.abs(id.c - ysL[3]) > tol) bad.ts.push([tag, '아래 숫자 중심', +(id.c - ysL[3]).toFixed(2), ysL[3]]);
          if (iu.top < ysL[0] - 0.02) bad.ts.push([tag, '위 숫자가 5선 위로', +iu.top.toFixed(2), ysL[0]]);
          if (id.bot > ysL[4] + 0.02) bad.ts.push([tag, '아래 숫자가 1선 아래로', +id.bot.toFixed(2), ysL[4]]);
          if (iu.bot > ysL[2] + 0.02) bad.ts.push([tag, '위 숫자가 가운데 줄 아래로', +iu.bot.toFixed(2), ysL[2]]);
          if (id.top < ysL[2] - 0.02) bad.ts.push([tag, '아래 숫자가 가운데 줄 위로', +id.top.toFixed(2), ysL[2]]);
        } else if (ysL.length === 1) {                /* 단선 리듬보 — 그은 줄을 가운데 두고 위아래 대칭 */
          const up = ysL[0] - iu.c, dn = id.c - ysL[0];
          if (Math.abs(up - dn) > tol) bad.ts.push([tag, '위아래 대칭 아님', +up.toFixed(2), +dn.toFixed(2)]);
          if (iu.bot > ysL[0] + 0.02) bad.ts.push([tag, '위 숫자가 줄을 넘어옴', +iu.bot.toFixed(2), ysL[0]]);
          if (id.top < ysL[0] - 0.02) bad.ts.push([tag, '아래 숫자가 줄을 넘어옴', +id.top.toFixed(2), ysL[0]]);
        }
      }
      /* 점과 겹치는지 볼 때는 머리를 정확한 타원 상자로 잰다 — 회전(-20°)된 타원은
         getBoundingClientRect 가 실제보다 20% 가까이 큰 상자를 돌려주어,
         붙지도 않은 점을 ‘겹침’으로 잘못 잡는다(2026-12-11). */
      const exactBox = el => {
        const tag = el.tagName.toLowerCase();
        const cls = el.getAttribute('class') || '';
        if (tag !== 'ellipse' && cls !== 'nhh') return box(el);
        const tf = el.transform.baseVal.consolidate();
        let th = tf ? Math.atan2(tf.matrix.b, tf.matrix.a) : 0;
        let cx, cy, rx, ry;
        if (tag === 'ellipse') {
          cx = +el.getAttribute('cx'); cy = +el.getAttribute('cy');
          rx = +el.getAttribute('rx'); ry = +el.getAttribute('ry');
        } else {
          const bb = el.getBBox();
          rx = bb.width / 2; ry = bb.height / 2;
          cx = (tf ? tf.matrix.e : 0) + (bb.x + rx) * Math.cos(th) - (bb.y + ry) * Math.sin(th);
          cy = (tf ? tf.matrix.f : 0) + (bb.x + rx) * Math.sin(th) + (bb.y + ry) * Math.cos(th);
          th = 0;                       /* 이미 회전해 옮긴 자리 — 상자는 축에 나란한 타원 */
        }
        const c = Math.cos(th), sn = Math.sin(th);
        const w = 2 * Math.sqrt(rx * rx * c * c + ry * ry * sn * sn);
        const h = 2 * Math.sqrt(rx * rx * sn * sn + ry * ry * c * c);
        return { x0: cx - w / 2, x1: cx + w / 2, y0: cy - h / 2, y1: cy + h / 2 };
      };
      const hit = (a, b) => {
        const ox = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0);
        const oy = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
        return (ox > TOL && oy > TOL) ? [ox, oy] : null;
      };
      const glyphBoxes = glyphs.map(g => [g.tagName + '.' + (g.getAttribute('class') || ''), box(g)]);

      /* (i) 8분·16분·셋잇단 8분값 음표 — 갈고리가 있거나 빔에 묶여야 한다.
         (점4분음표 뒤의 8분음표가 꼬리 없이 4분음표처럼 보이던 실수) */
      const beamsAll = [...svg.querySelectorAll('line.beam')];
      svg.querySelectorAll('g.beat').forEach(g => {
        const dur = parseFloat(g.getAttribute('data-d'));
        if (isNaN(dur)) return;
        const stem = g.querySelector('line.stem');
        if (!stem) return;                                  /* 온음표 */
        const flags = g.querySelectorAll('path.flag').length;
        let want = 0;
        if (Math.abs(dur - 0.25) < 0.02) want = 2;
        else if (Math.abs(dur - 0.5) < 0.02 || Math.abs(dur - 0.75) < 0.02 || Math.abs(dur - 1 / 3) < 0.02) want = 1;
        const sx = +stem.getAttribute('x1'), sy2 = +stem.getAttribute('y2');
        /* (k) 기둥 방향 — 가운데 줄 기준. 셋잇단은 빔 한 방향으로 묶느라 다를 수 있어 뺀다 */
        const gi = parseInt(g.getAttribute('data-i'), 10);
        const stp = stepOf[gi];
        const t3 = [1, 2, 0.5].some(v => Math.abs(dur * 3 - v) < 0.02);
        if (stp != null && !t3) {
          const wantUp = stp < 4;
          const isUp = sy2 < +stem.getAttribute('y1');
          if (wantUp !== isUp) bad.stemDir.push([tag, 'step ' + stp, wantUp ? '위' : '아래', isUp ? '위' : '아래']);
        }
        const beamed = beamsAll.some(b => {
          const y = +b.getAttribute('y1'), xa = +b.getAttribute('x1'), xb = +b.getAttribute('x2');
          return Math.abs(y - sy2) < 0.8 && sx >= Math.min(xa, xb) - 0.6 && sx <= Math.max(xa, xb) + 0.6;
        });
        if (want === 0) {
          if (flags) bad.flag.push([tag, '갈고리 붙음', dur, flags]);
        } else if (!beamed && flags !== want) {
          bad.flag.push([tag, '갈고리 없음', dur, 'flags=' + flags, 'want=' + want]);
        }
        /* (j) 빔에 닿는 자리의 기둥은 빔 줄까지 닿아야 한다 */
        beamsAll.forEach(b => {
          if ((b.getAttribute('class') || '').indexOf('thin') >= 0) return;
          const y = +b.getAttribute('y1'), xa = +b.getAttribute('x1'), xb = +b.getAttribute('x2');
          if (sx >= Math.min(xa, xb) - 0.6 && sx <= Math.max(xa, xb) + 0.6 && Math.abs(sy2 - y) > 0.8)
            bad.beamGap.push([tag, dur, sx, sy2, y, +Math.abs(sy2 - y).toFixed(1)]);
        });
      });

      /* (h) 점(점음표·점쉼표) — 한눈에 보이는 크기인지, 자기 음표 머리·기둥·이웃 음표·
         쉼표와 하나도 겹치지 않는지, 오선 줄 위에 걸치지 않는지 */
      const ysD = lines.map(l => +l.getAttribute('y1')).sort((a, b) => a - b);
      /* 단선은 음표 크기(s)를 svg 의 data-s 에서 읽는다 — 세로 한 마디 단은 마디마다
         음표 크기가 달라(13.6·k) 예전처럼 8.2 로 고정할 수 없다. */
      const svgS = parseFloat(svg.dataset.s || 0) || 8.2;
      const spD = ysD.length === 5 ? (ysD[4] - ysD[0]) / 4 : svgS;
      [...svg.querySelectorAll('circle.ndot')].forEach(d => {
        const db = box(d);
        const rr = +d.getAttribute('r');
        svgDots++;
        if (rr < (rhythm ? 0.28 : 0.21) * spD) bad.dot.push([tag, 'small', +(rr / spD).toFixed(3)]);
        glyphs.forEach(g => {
          if (g === d) return;
          const h = hit(db, exactBox(g));
          if (h) bad.dotOverlap.push([tag, g.tagName.toLowerCase() + '.' + (g.getAttribute('class') || ''),
            +h[0].toFixed(1), +h[1].toFixed(1)]);
        });
        ysD.forEach(y => {              /* 줄 위에 걸치지 않는다 */
          if (db.y0 < y - 0.02 && db.y1 > y + 0.02) bad.dotLine.push([tag, +db.y0.toFixed(2), +db.y1.toFixed(2), y]);
        });
      });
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

      /* (f)(g) 음표 머리 크기 — 재어진(그려진) 상자로 잰다.
         · 오선: 세로 높이가 한 칸의 0.98 배를 넘지 않아 위아래 줄을 덮지 않는다.
           칸에 놓인 음표는 위아래 줄에 닿지 않고, 줄에 놓인 음표는 제 줄만 덮는다.
         · 단선 리듬보: 위아래 줄이 없으므로 오선 머리보다 확실히 크다(세로 1.15 s 이상).
           대신 마디줄·글자와 절대 겹치지 않아야 한다. */
      const ys = lines.map(l => +l.getAttribute('y1')).sort((a, b) => a - b);
      const sp = ys.length === 5 ? (ys[4] - ys[0]) / 4 : (ys.length === 1 ? (parseFloat(svg.dataset.s || 0) || 8.2) : 0);
      svg.querySelectorAll('g.beat').forEach(g => {
        const el = g.querySelector('ellipse.nh') || g.querySelector('path.nhh') || g.querySelector('path.nw');
        if (!el) return;
        const gm = geomOf(el);
        const h = gm.h, w = gm.w, cy = gm.cy;
        const bb = { x0: gm.cx - w / 2, x1: gm.cx + w / 2, y0: cy - h / 2, y1: cy + h / 2 };
        const kind = el.tagName === 'ellipse' ? 'nh' : (el.getAttribute('class') === 'nhh' ? 'nhh' : 'nw');
        heads++;
        if (ys.length === 1) {
          if (h < 1.15 * sp || w < 1.35 * sp) bad.head.push([tag, kind, 'rhythm-small', +(h / sp).toFixed(3), +(w / sp).toFixed(3), sp]);
          if (h > 2.0 * sp) bad.head.push([tag, kind, 'rhythm-huge', +(h / sp).toFixed(3), sp]);
          bars.forEach(b => {                 /* 단선: 머리가 마디줄을 건드리지 않는다 */
            const o = hit(bb, box(b));
            if (o) bad.headBar.push([tag, kind, +o[0].toFixed(1)]);
          });
          [...svg.querySelectorAll('.bnum, .lyr')].forEach(t => {
            const o = hit(bb, box(t));
            if (o) bad.headText.push([tag, kind, t.getAttribute('class'), +o[0].toFixed(1)]);
          });
          return;
        }
        if (sp && h > 0.98 * sp) bad.head.push([tag, kind, 'height', +(h / sp).toFixed(3), sp]);
        const p = (cy - ys[0]) / sp;                  /* 줄 번호 (정수면 줄 위, .5 면 칸) */
        const near = Math.round(p);
        if (Math.abs(p - near) < 0.12) {              /* 줄 위 — 제 줄만 덮고 이웃 줄은 건드리지 않는다 */
          if (bb.y0 <= ys[near] - sp + 0.02 || bb.y1 >= ys[near] + sp - 0.02)
            bad.head.push([tag, kind, 'line', +bb.y0.toFixed(2), +bb.y1.toFixed(2), ys[near], sp]);
        } else {                                      /* 칸 — 위아래 줄에 닿지 않는다 */
          const up = Math.floor(p), dn = Math.ceil(p);
          if (bb.y0 <= ys[up] + 0.02 || bb.y1 >= ys[dn] - 0.02)
            bad.head.push([tag, kind, 'space', +bb.y0.toFixed(2), +bb.y1.toFixed(2), ys[up], ys[dn], sp]);
        }
      });
    });
  }
  const cut = (arr) => [arr.length, arr.slice(0, 3)];
  return { n: pages.length, systems: systems, heads: heads, dots: svgDots,
           centre: cut(bad.centre), span: cut(bad.span),
           overlap: cut(bad.overlap), mark: cut(bad.mark),
           inkText: cut(bad.inkText), clip: cut(bad.clip), head: cut(bad.head),
           headBar: cut(bad.headBar), headText: cut(bad.headText),
           dot: cut(bad.dot), dotOverlap: cut(bad.dotOverlap), dotLine: cut(bad.dotLine),
           flag: cut(bad.flag), beamGap: cut(bad.beamGap), stemDir: cut(bad.stemDir),
           ts: cut(bad.ts) };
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
  if (sw.getBoundingClientRect().height < 24) out.push(['score-h', Math.round(sw.getBoundingClientRect().height)]);
  const ids = ['playBtn', 'prevBtn', 'nextBtn', 'instChip', 'repBtn', 'bpmSeg', 'metroBtn'];
  ids.forEach(id => {
    const el = document.getElementById(id);
    const r = el.getBoundingClientRect();
    if (r.left < -1 || r.right > innerWidth + 1 || r.top < -1 || r.bottom > innerHeight + 1) {
      out.push(['offscreen:' + id, Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)]);
    }
  });
  /* 단추 글자가 세로로 꺾이지 않는지 — 글자 상자 높이가 한 줄의 1.7배를 넘으면 꺾인 것 */
  ['pbTxt', 'repLbl', 'instChipTxt'].forEach(id => {
    const el = document.getElementById(id);
    if (!el || el.getClientRects().length === 0) return;
    const r = el.getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(el).fontSize) || 12;
    if (r.height > fs * 1.7) out.push(['wrapped:' + id, Math.round(r.height), Math.round(fs)]);
  });
  /* 글자가 단추 밖으로 잘려 나가는지 */
  ['playBtn', 'metroBtn', 'nextBtn', 'prevBtn', 'coverStart'].forEach(id => {
    const el = document.getElementById(id);
    if (!el || el.getClientRects().length === 0) return;
    if (el.scrollWidth > el.clientWidth + 1) out.push(['text-cut:' + id, el.scrollWidth, el.clientWidth]);
  });
  return out;
}
"""

COVER = r"""
() => {
  const out = [];
  const de = document.scrollingElement;
  if (de.scrollWidth > innerWidth + 1) out.push(['doc-x', de.scrollWidth, innerWidth]);
  const cv = document.getElementById('cover');
  const cr = cv.getBoundingClientRect();
  ['coverStart', 'coverPicker', 'coverInst'].forEach(id => {
    const el = document.getElementById(id);
    const r = el.getBoundingClientRect();
    if (r.width === 0) return;
    if (r.left < -1 || r.right > innerWidth + 1 || r.top < -1 || r.bottom > innerHeight + 1)
      out.push(['offscreen:' + id, Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom), innerWidth, innerHeight]);
  });
  /* 제목이 한 줄인지 — 글자 상자들의 윗변을 모아 줄 수를 센다 (이모지가 줄 높이를 키운다) */
  const t = document.querySelector('.cover-title');
  const tr = t.getBoundingClientRect();
  const rng = document.createRange();
  rng.selectNodeContents(t);
  const tf0 = parseFloat(getComputedStyle(t).fontSize) || 20;
  const ws = getComputedStyle(t).whiteSpace;
  if (ws.indexOf('nowrap') >= 0) {
    if (t.scrollWidth > t.clientWidth + 1) out.push(['title-cut', t.scrollWidth, t.clientWidth]);
  } else {
    const tops = [...rng.getClientRects()].filter(r => r.width > 1).map(r => r.top).sort((a, b) => a - b);
    let lines = 0, prev = -9999;
    tops.forEach(y => { if (y - prev > tf0 * 0.55) { lines++; prev = y; } });
    if (lines > 1) out.push(['title-wrap', lines, Math.round(tr.height)]);
  }
  if (tr.left < -1 || tr.right > innerWidth + 1) out.push(['title-x', Math.round(tr.left), Math.round(tr.right)]);
  const lab = document.querySelector('.ci-label');
  const lr = lab.getBoundingClientRect();
  const lcs = getComputedStyle(lab);
  const llh = parseFloat(lcs.lineHeight) || parseFloat(lcs.fontSize) * 1.35;
  if (lr.height > llh * 1.6) out.push(['inst-label-wrap', Math.round(lr.height), Math.round(llh)]);
  const st = document.getElementById('coverStart');
  if (st.getBoundingClientRect().bottom > innerHeight - 1) out.push(['start-bottom', Math.round(st.getBoundingClientRect().bottom)]);
  const inst = [...document.querySelectorAll('#coverInst button')].filter(b => b.scrollWidth > b.clientWidth + 1);
  if (inst.length) out.push(['inst-btn-cut', inst.map(b => b.textContent)]);
  return out;
}
"""

CARDCHECK = r"""
() => {
  const out = [];
  const R = el => el.getBoundingClientRect();
  const card = document.getElementById('card'), cr = R(card);
  /* 부제 — 한 글자씩 세로로 꺾이지 않는지 (두 줄까지 허용, 폭은 카드의 절반 이상) */
  const ex = document.getElementById('exNo');
  const txt = (ex.textContent || '').trim();
  if (txt) {
    const exr = R(ex);
    const fs = parseFloat(getComputedStyle(ex).fontSize) || 11;
    const rng = document.createRange(); rng.selectNodeContents(ex);
    const tops = [...rng.getClientRects()].filter(r => r.width > 0.5).map(r => r.top).sort((a, b) => a - b);
    let lines = 0, prev = -9999;
    tops.forEach(y => { if (y - prev > fs * 0.55) { lines++; prev = y; } });
    if (lines > 2) out.push(['부제 세로 꺾임', txt, lines]);
    /* 두 줄로 접힌 부제는 카드 가로 폭을 다 써야 한다(한 글자씩 꺾이지 않게) */
    if (lines === 2 && exr.width < cr.width * 0.5) out.push(['부제 폭 좁음', txt, Math.round(exr.width), Math.round(cr.width)]);
    if (exr.right > cr.right + 1 || exr.left < cr.left - 1) out.push(['부제 가로 넘침', txt, Math.round(exr.left), Math.round(exr.right)]);
  }
  /* 카드 속 내용이 카드 아래로 밀려나는지 (조작 단추·빠르기 줄) */
  [...card.children].forEach(el => {
    const r = R(el);
    if (!r.height) return;
    if (r.bottom > cr.bottom + 1) out.push(['카드 밖', el.className || el.id, Math.round(r.bottom), Math.round(cr.bottom)]);
  });
  const ctl = card.querySelector('.controls'), pr = R(document.querySelector('.pager'));
  const ctlr = R(ctl);
  if (ctlr.bottom > pr.top + 1) out.push(['조작줄·이전다음 겹침', Math.round(ctlr.bottom), Math.round(pr.top)]);
  if (ctlr.bottom > cr.bottom + 1) out.push(['조작줄 카드 밖', Math.round(ctlr.bottom), Math.round(cr.bottom)]);
  ['playBtn', 'bpmSeg', 'metroBtn'].forEach(id => {
    const r = R(document.getElementById(id));
    if (r.bottom > cr.bottom + 1 || r.top < cr.top - 1) out.push(['단추 카드 밖', id, Math.round(r.top), Math.round(r.bottom), Math.round(cr.top), Math.round(cr.bottom)]);
  });
  /* 제목·부제·설명이 카드 밖으로 나가거나 잘려 보이지 않는지 */
  ['exNo', 'exTitle', 'exGuide'].forEach(id => {
    const el = document.getElementById(id);
    if (!el || !el.offsetHeight) return;
    const r = R(el);
    if (r.bottom > cr.bottom + 1 || r.top < cr.top - 1) out.push(['글자 카드 밖', id, Math.round(r.top), Math.round(r.bottom), Math.round(cr.top), Math.round(cr.bottom)]);
    if (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2) out.push(['글자 잘림', id, el.scrollHeight, el.clientHeight, el.scrollWidth, el.clientWidth]);
  });
  /* 단계 탭 — 한 줄에 다 들어오고 잘리지 않는지 */
  const st = document.getElementById('stages'), sx = R(st);
  const btns = [...st.querySelectorAll('button')];
  const tops2 = btns.map(b => Math.round(R(b).top));
  if (new Set(tops2).size > 1) out.push(['단계탭 두 줄', tops2.join(',')]);
  btns.forEach(b => {
    const r = R(b);
    if (r.right > sx.right + 1 || r.left < sx.left - 1) out.push(['단계탭 가로 잘림', b.innerText.trim(), Math.round(r.left), Math.round(r.right), Math.round(sx.left), Math.round(sx.right)]);
    if (b.scrollWidth > b.clientWidth + 1) out.push(['단계탭 글자 잘림', b.innerText.trim(), b.scrollWidth, b.clientWidth]);
  });
  if (st.scrollWidth > st.clientWidth + 1) out.push(['단계탭 넘침', st.scrollWidth, st.clientWidth]);
  /* 악보 — 칸에 딱 두 단(1단·2단)이 꽉 차 보이는지, 밀어 보세요 배지가 없는지
     · 모든 단이 칸 폭을 거의 다 쓴다
     · 처음 자리에서 정확히 두 단이 다 보인다(한 단짜리 곡은 한 단)
     · 보이는 단들이 칸 높이의 85% 이상을 채운다 */
  const sw = document.getElementById('scoreWrap'), swr = R(sw);
  if (document.querySelector('.score-more')) out.push(['밀어 보세요 배지 남음']);
  const sysSvg = [...sw.querySelectorAll('svg.sys')];
  if (sysSvg.length) {
    sysSvg.forEach((s, i) => {
      const r = R(s);
      if (r.width < swr.width * 0.9) out.push(['악보 좁음', i, Math.round(r.width), Math.round(swr.width)]);
    });
    const vis = sysSvg.filter(s => { const r = R(s); return r.top >= swr.top - 2 && r.bottom <= swr.bottom + 2; });
    const want = Math.min(2, sysSvg.length);
    if (vis.length !== want) out.push(['한 화면 단 수', vis.length, want, sysSvg.length]);
    if (sysSvg.length >= 2 && vis.length) {
      const span2 = R(vis[vis.length - 1]).bottom - R(vis[0]).top;
      if (span2 < swr.height * 0.85) out.push(['악보가 칸을 덜 채움', Math.round(span2), Math.round(swr.height)]);
    }
  }
  return out;
}
"""

FIT = r"""
() => {
  const q = s => document.querySelector(s);
  const vis = el => el && !el.hidden && getComputedStyle(el).display !== 'none';
  const r = el => el.getBoundingClientRect();
  const out = [];
  const de = document.documentElement;
  if (de.scrollHeight > innerHeight + 1) out.push(['문서 세로 스크롤', de.scrollHeight, innerHeight]);
  const c = q('#cover');
  if (vis(c)) {
    if (c.scrollHeight > c.clientHeight + 1) out.push(['표지 안 스크롤', c.scrollHeight, c.clientHeight]);
    ['#coverStart', '#coverPicker', '#coverInst'].forEach(id => {
      const el = q(id), b = r(el);
      if (b.width === 0) return;
      if (b.top < -1 || b.bottom > innerHeight + 1) out.push(['표지 밖 ' + id, Math.round(b.top), Math.round(b.bottom), innerHeight]);
    });
    /* 악기 이름이 …로 잘리지 않는지 */
    [...document.querySelectorAll('#coverInst button')].forEach(b => {
      if (b.scrollWidth > b.clientWidth + 1) out.push(['악기 이름 잘림', b.textContent, b.scrollWidth, b.clientWidth]);
      const t = b.getBoundingClientRect();
      if (t.height > 44) out.push(['악기 단추 세로 넘침', b.textContent, Math.round(t.height)]);
    });
  }
  const p = q('#practice');
  if (vis(p)) {
    if (p.scrollHeight > p.clientHeight + 1) out.push(['연습 화면 안 스크롤', p.scrollHeight, p.clientHeight]);
    ['#nextBtn', '#prevBtn', '#playBtn'].forEach(id => {
      const b = r(q(id));
      if (b.width === 0) return;
      if (b.top < -1 || b.bottom > innerHeight + 1) out.push(['연습 밖 ' + id, Math.round(b.top), Math.round(b.bottom), innerHeight]);
    });
    const sw = q('#scoreWrap');
    const floor = Math.min(60, Math.round(innerHeight * 0.14));
    if (sw.getBoundingClientRect().height < floor) out.push(['악보 칸 납작', Math.round(sw.getBoundingClientRect().height), floor]);
  }
  return out;
}
"""

SMALL = [(280, 480), (360, 510), (280, 560), (320, 640), (385, 162), (500, 235)]
BIG = [(360, 760), (390, 844), (760, 360), (1280, 800)]
# 화면마다 볼 글자 배율 — 낮은 세로 화면은 삼성 인터넷 '글자 크게'를 흉내 내 1.5배까지
ZOOMS = {(280, 480): (1.0, 1.5), (360, 510): (1.0, 1.5)}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])

    # ── 1. 화면 크기별 표지·연습 화면 ──
    for (W, H) in SMALL + BIG:
        zooms = ZOOMS.get((W, H)) or ((1.0, 1.35) if (W, H) in SMALL else (1.0,))
        for z in zooms:
            ctx = b.new_context(viewport={'width': W, 'height': H}, locale='ko-KR')
            page = ctx.new_page()
            errs = []
            page.on('pageerror', lambda e: errs.append(str(e)))
            page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            page.goto(BASE, wait_until='load')
            page.wait_for_timeout(350)
            tag = '%dx%d%s' % (W, H, '' if z == 1.0 else ' 글자1.35배')
            if z != 1.0:
                page.evaluate(ZOOM, z)
                page.wait_for_timeout(220)

            bad = page.evaluate(COVER)
            check('표지 ' + tag, not bad, str(bad))
            fit = page.evaluate(FIT)
            check('표지 한 화면 ' + tag, not fit, str(fit))

            if page.is_visible('#coverPicker'):
                page.click('#coverPicker')
                page.wait_for_timeout(250)
                bad = page.evaluate("() => { const d=document.scrollingElement; const l=document.getElementById('pickerList'); return [d.scrollWidth>innerWidth+1, l.scrollWidth>l.clientWidth+2]; }")
                check('과 고르기 ' + tag, not bad[0] and not bad[1], str(bad))
                page.click('#pickerClose')
                page.wait_for_timeout(150)
            else:
                check('과 고르기 ' + tag, True, '아주 낮은 화면 — 표지에는 숨기고 연습 화면 ’과’ 단추로 연다')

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
            fit = page.evaluate(FIT)
            check('연습 한 화면 ' + tag, not fit, str(fit))
            check('JS 오류 ' + tag, not errs, str(errs[:2]))
            ctx.close()

    # ── 1.5 181화면 전수 — 카드 머리·단계 탭·조작 단추·악보 크기 (세로·가로, 큰 글자) ──
    for (W, H, z, tag) in [(360, 740, 1.45, '세로 360×740 글자1.45'),
                           (360, 740, 1.0, '세로 360×740'),
                           (760, 360, 1.45, '가로 760×360 글자1.45'),
                           (760, 360, 1.0, '가로 760×360')]:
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
            page.wait_for_timeout(350)
        total = page.evaluate('window.__rb.pages.length')
        bads = []
        for i in range(total):
            page.evaluate('n => window.__rb.go(n)', i)
            page.wait_for_timeout(12)
            o = page.evaluate(CARDCHECK)
            if o:
                bads.append((i, page.evaluate('window.__rb.cur().lesson.no'),
                             page.evaluate('window.__rb.cur().item.title'), o[:2]))
        check('카드 머리·단계 탭·악보 %d화면 ' % total + tag, not bads, str(bads[:3]))

        # 다단 악보(9과 응용 환희의 송가): 첫 단부터 크게 + 재생하면 지금 단으로 따라오기
        page.evaluate("""() => { const P = window.__rb.pages; let i = -1;
            P.forEach((p, k) => { if (p.lesson.no === 9 && p.item.title.indexOf('환희의 송가') >= 0 && i < 0) i = k; });
            window.__rb.go(i); }""")
        page.wait_for_timeout(200)
        fol = page.evaluate("""() => {
            const b = document.getElementById('scoreWrap');
            const svgs = [...b.querySelectorAll('svg.sys')];
            const start = Math.round(b.scrollTop);
            const last = [...svgs[svgs.length - 1].querySelectorAll('.beat')].pop();
            const i = +last.getAttribute('data-i');
            window.__rb.follow(i);
            return { sys: svgs.length, start: start, i: i };
        }""")
        page.wait_for_timeout(700)
        fol2 = page.evaluate("""() => {
            const b = document.getElementById('scoreWrap');
            const svgs = [...b.querySelectorAll('svg.sys')];
            const br = b.getBoundingClientRect();
            const last = svgs[svgs.length - 1], prev = svgs[svgs.length - 2];
            const lr = last.getBoundingClientRect();
            return { top: Math.round(b.scrollTop),
                     vis: lr.top >= br.top - 3 && lr.bottom <= br.bottom + 3,
                     prevVis: !prev || (() => { const r = prev.getBoundingClientRect();
                       return r.top >= br.top - 3 && r.bottom <= br.bottom + 3; })() };
        }""")
        check('재생 따라가기 ' + tag, fol['sys'] < 2 or (fol2['vis'] and fol2['prevVis']),
              '단 %d · 처음 %d → 따라간 뒤 %d (끝 단 보임 %s · 앞 단 보임 %s)' %
              (fol['sys'], fol['start'], fol2['top'], fol2['vis'], fol2['prevVis']))
        check('JS 오류(전수) ' + tag, not errs, str(errs[:2]))
        ctx.close()

    # ── 1.6 세로 — 언제나 딱 두 단, 1단만 보이고 아래가 텅 비는 일 없음 (181화면 전수) ──
    TWOSYS = r"""
() => {
  const b = document.getElementById('scoreWrap'), br = b.getBoundingClientRect();
  const list = [...b.querySelectorAll('svg.sys')];
  if (!list.length) return [['악보 없음']];
  const out = [], vis = [], part = [];
  list.forEach((s, j) => {
    const r = s.getBoundingClientRect();
    if (r.top >= br.top - 2 && r.bottom <= br.bottom + 2) vis.push(j);
    else {
      const ov = Math.min(r.bottom, br.bottom) - Math.max(r.top, br.top);
      if (ov > 6) part.push([j, Math.round(ov)]);
    }
    if (r.width < br.width * 0.9) out.push(['악보 좁음', j, Math.round(r.width), Math.round(br.width)]);
  });
  const want = Math.min(2, list.length);
  if (vis.length !== want) out.push(['한 화면 단 수', vis.length, want, list.length]);
  if (part.length) out.push(['반쯤 걸친 단', part]);
  if (list.length >= 2 && vis.length === 2) {
    const span2 = list[vis[1]].getBoundingClientRect().bottom - list[vis[0]].getBoundingClientRect().top;
    if (span2 < br.height * 0.85) out.push(['악보가 칸을 덜 채움', Math.round(span2), Math.round(br.height)]);
  }
  return out.length ? out : null;
}
"""
    for (W, H, z, tg) in [(360, 740, 1.45, '세로 360×740 글자1.45'), (360, 740, 1.0, '세로 360×740'),
                          (360, 620, 1.45, '세로 360×620 글자1.45'), (280, 560, 1.45, '세로 280×560 글자1.45')]:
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
        bads = []
        for i in range(total):
            page.evaluate('n => window.__rb.go(n)', i)
            page.wait_for_timeout(14)
            o = page.evaluate(TWOSYS)
            if o:
                bads.append((i, page.evaluate('window.__rb.cur().lesson.no'),
                             page.evaluate('window.__rb.cur().item.title'), o[:2]))
        check('딱 두 단·빈 여백 없음 %d화면 ' % total + tg, not bads, str(bads[:3]))
        # 4단 곡 — 1단 연주 중 [1,2], 2단으로 넘어가면 [2,3], 3단이면 [3,4]
        page.evaluate("""() => { const P = window.__rb.pages; let i = -1;
            P.forEach((p, k) => { if (p.item.title === '디스 올드 맨 점리듬' && p.systems.length >= 4 && i < 0) i = k; });
            window.__rb.go(i); }""")
        page.wait_for_timeout(300)
        nS = page.evaluate('window.__rb.cur().systems.length')
        W3 = []
        for ci in range(1, nS):
            page.evaluate("i => window.__rb.follow(window.__rb.cur().systems[i].index0)", ci)
            page.wait_for_timeout(800)
            W3.append(page.evaluate("""(i) => {
                const b = document.getElementById('scoreWrap'), br = b.getBoundingClientRect();
                const list = [...b.querySelectorAll('svg.sys')];
                const vis = list.map((s, j) => { const r = s.getBoundingClientRect();
                  return (r.top >= br.top - 2 && r.bottom <= br.bottom + 2) ? j : -1; }).filter(j => j >= 0);
                return { cur: i, vis: vis };
            }""", ci))
        ok3 = all(sorted(o['vis']) == [min(o['cur'], nS - 2), min(o['cur'], nS - 2) + 1] for o in W3)
        check('다음 단 미리 보임(세로) ' + tg, nS < 2 or ok3, '%d단 %s' % (nS, W3))
        # 멈추면 [1단, 2단]으로 돌아오는지
        if nS >= 3:
            page.evaluate('window.__rb.stop()')
            page.wait_for_timeout(900)
            back = page.evaluate("() => Math.round(document.getElementById('scoreWrap').scrollTop)")
            check('정지하면 첫 단으로 ' + tg, back <= 2, 'scrollTop=%d' % back)
        check('JS 오류(두 단) ' + tg, not errs, str(errs[:2]))
        ctx.close()

    # ── 1.7 아주 좁은 화면(삼성 인터넷 글자 크게 = 화면 200px 남짓) ──
    #   목사님 기기: '11과 · 3' 뒤의 '/ 8'이 알토 E♭ 단추에 가려지고, 조작 단추가
    #   서로 크기가 달랐다(2026-12-11). 좁은 폭에서도 과·번호가 잘리지 않고,
    #   네 단추(듣기·반복·60|72·메트로놈)가 같은 높이이며, 악보 칸이 화면의 절반을 넘는지.
    NARROW = r"""
    () => {
      const pr = document.getElementById('progress'), inst = document.getElementById('instChip');
      const a = pr.getBoundingClientRect(), b = inst.getBoundingClientRect();
      const ctl = ['playBtn', 'repBtn', 'bpmSeg', 'metroBtn'].map(id => {
        const e = document.getElementById(id), r = e.getBoundingClientRect();
        return { id: id, h: +r.height.toFixed(1), cut: e.scrollWidth - e.clientWidth };
      });
      return {
        txt: pr.textContent, cut: pr.scrollWidth - pr.clientWidth,
        gap: b.left - a.right, right: a.right, prLeft: a.left,
        doc: document.scrollingElement.scrollWidth - innerWidth,
        ctl: ctl, score: document.getElementById('scoreWrap').clientHeight / innerHeight,
        cls: document.getElementById('practice').className,
      };
    }"""
    for (W, H, z, tg) in [(190, 420, 1.0, '190×420'), (197, 427, 1.0, '197×427'),
                          (210, 480, 1.0, '210×480'), (240, 520, 1.0, '240×520'),
                          (288, 560, 1.0, '288×560'), (360, 640, 1.45, '360×640 글자1.45')]:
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
            page.wait_for_timeout(200)
            page.evaluate('() => window.dispatchEvent(new Event("resize"))')
            page.wait_for_timeout(600)
        # 가장 긴 제목(21과 · 10 / 10)과 목사님이 짚으신 화면(11과 · 3 / 7)
        spots = [('21과 마지막', page.evaluate('() => window.__rb.pages.length - 1'))]
        spots.append(('11과 거꾸로 점리듬', page.evaluate("""() => { const P = window.__rb.pages; let x = -1;
            P.forEach((p, k) => { if (p.lesson.no === 11 && p.item.title === '거꾸로 점리듬' && x < 0) x = k; }); return x; }""")))
        for name, idx in spots:
            page.evaluate('n => window.__rb.go(n)', idx)
            page.wait_for_timeout(500)
            m = page.evaluate(NARROW)
            check('상단 과·번호 안 잘림 %s %s' % (tg, name), m['cut'] <= 0 and m['doc'] <= 1,
                  '%s 자름 %d · 문서넘침 %d · 오른쪽 %.1f' % (m['txt'].strip(), m['cut'], m['doc'], m['right']))
            check('과·번호가 악기 단추에 안 가림 %s %s' % (tg, name), m['gap'] >= 0,
                  '간격 %.1fpx' % m['gap'])
            hs = [c['h'] for c in m['ctl']]
            check('조작 단추 네 개 높이 같음 %s %s' % (tg, name), max(hs) - min(hs) <= 0.6,
                  str([(c['id'], c['h']) for c in m['ctl']]))
            check('조작 단추 글자 안 잘림 %s %s' % (tg, name), all(c['cut'] <= 0 for c in m['ctl']),
                  str([(c['id'], c['cut']) for c in m['ctl']]))
            check('악보 칸 화면 절반 이상 %s %s' % (tg, name), m['score'] >= 0.55,
                  '%.1f%% %s' % (m['score'] * 100, m['cls']))
        check('JS 오류(좁은 화면) ' + tg, not errs, str(errs[:2]))
        ctx.close()

    # ── 2. 21과 전체 악보 조판 검사 (181화면) ──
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
    nts, tsb = eng['ts']
    check('박자표 숫자 잉크 자리(4번째 줄·2번째 줄·가운데 줄)', nts == 0,
          '어긋남 %d %s' % (nts, tsb[:3]))
    ni, it = eng['inkText']
    check('기둥·갈고리·빔과 글자 겹침 없음', ni == 0, '겹침 %d %s' % (ni, it[:2]))
    nsd, sd = eng['stemDir']
    check('기둥 방향(가운데 줄 기준)', nsd == 0, '어긋남 %d %s' % (nsd, sd[:3]))
    ncl, cl = eng['clip']
    check('악보 밖으로 나감 없음', ncl == 0, '넘침 %d %s' % (ncl, cl[:2]))
    nh, hh = eng['head']
    check('음표 머리 크기(오선 한 칸·단선 크게)', nh == 0, '머리 %d개 중 어긋남 %d %s' % (eng['heads'], nh, hh[:3]))
    nhb, hbb = eng['headBar']
    check('단선 머리·마디줄 겹침 없음', nhb == 0, '겹침 %d %s' % (nhb, hbb[:3]))
    nht, htt = eng['headText']
    check('단선 머리·글자 겹침 없음', nht == 0, '겹침 %d %s' % (nht, htt[:3]))
    nd, dd = eng['dot']
    check('점 크기(오선·단선 한눈에)', nd == 0, '점 %d개 중 작은 점 %d %s' % (eng['dots'], nd, dd[:3]))
    ndo, dov = eng['dotOverlap']
    check('점·음표·쉼표 겹침 없음', ndo == 0, '겹침 %d %s' % (ndo, dov[:3]))
    ndl, dl = eng['dotLine']
    check('점이 오선 줄 위에 걸치지 않음', ndl == 0, '걸침 %d %s' % (ndl, dl[:3]))
    nf, ff = eng['flag']
    check('8분·16분 음표마다 갈고리나 빔', nf == 0, '어긋남 %d %s' % (nf, ff[:3]))
    nbg, bg = eng['beamGap']
    check('빔이 기둥 끝에 닿음', nbg == 0, '뜬 빔 %d %s' % (nbg, bg[:3]))
    ctx.close()

    # ── 2b. 음표 간격·2분음표 고리·가로 두 줄 배치 (2026-12-11 목사님 지적) ──
    SPACING = r"""
() => {
  const pages = window.__rb.pages;
  const bad = { gap: [], edge: [], ring: [] };
  let sysN = 0, ringN = 0;
  const near = (a, b) => Math.abs(a - b) < 0.001;
  for (let n = 0; n < pages.length; n++) {
    window.__rb.go(n);
    document.querySelectorAll('#scoreWrap svg.sys').forEach((svg, si) => {
      const vb = svg.viewBox.baseVal, sr = svg.getBoundingClientRect(), k = sr.width / vb.width;
      if (!k) return;
      sysN++;
      const tag = pages[n].lesson.no + '과 ' + (pages[n].item.no || '') + ' ' + pages[n].item.title + ' sys' + si;
      const bars = [...svg.querySelectorAll('line.sf-bar,line.sf-bar-thick')]
        .map(b => ({ x: +b.getAttribute('x1'), cls: b.getAttribute('class') })).sort((a, b) => a.x - b.x);
      const beats = [...svg.querySelectorAll('g.beat')].map(g => {
        const head = g.querySelector('ellipse.nh') || g.querySelector('path.nhh') ||
                     g.querySelector('path.nw') || g.querySelector('.rest path, .rest rect, .rest-h');
        if (!head) return null;
        const r = head.getBoundingClientRect();
        /* 잉크 끝은 머리만이 아니라 기둥·갈고리·점·빔까지 — 그것까지 마디줄과의 사이로 센다 */
        let L = r.left, Rr = r.right;
        g.querySelectorAll('ellipse, path, line, circle, rect').forEach(e => {
          if ((e.getAttribute('class') || '') === 'band') return;
          const q = e.getBoundingClientRect();
          if (!q.width) return;
          L = Math.min(L, q.left); Rr = Math.max(Rr, q.right);
        });
        return { x: ((r.left + r.right) / 2 - sr.left) / k,
                 l: (L - sr.left) / k, r: (Rr - sr.left) / k,
                 rh: (r.right - sr.left) / k,
                 rest: !!g.querySelector('.rest, .rest-h'),
                 d: parseFloat(g.getAttribute('data-d')) || 0 };
      }).filter(Boolean);
      /* 박 길이를 쌓아 마디로 나눈다 */
      let t = 0, cur = [], meas = [];
      beats.forEach(b => {
        if (cur.length && Math.floor((t + 1e-6) / 4) !== Math.floor((t - cur[cur.length - 1].d + 1e-6) / 4)) {
          meas.push(cur); cur = [];
        }
        b.t = t; cur.push(b); t += b.d;
      });
      if (cur.length) meas.push(cur);
      let mStart = 0;
      meas.forEach(m => {
        const xs = m.map(b => b.x);
        const mT0 = m[0].t;
        m.forEach(b => { b.t = b.t - mT0; });
        if (m.some(b => b.rest)) { mStart++; return; }   /* 쉼표 자리는 글자 그림이 가운데가 아니라 건너뛴다 */
        if (Math.abs(m.reduce((a2, b2) => a2 + b2.d, 0) - 4) > 0.05) { mStart++; return; }   /* 그림을 못 찾은 음이 있으면 건너뛴다 */
        /* 그 마디 폭을 음표 자리로 되짚는다 — 첫 음표와 끝 음표의 시간 차이로 */
        let mwEst = 0;
        if (m.length >= 2) {
          const dt = (m[m.length - 1].t + m[m.length - 1].d / 2) - (m[0].t + m[0].d / 2);
          if (dt > 0.1) mwEst = (xs[xs.length - 1] - xs[0]) / (dt / 4);
        }
        /* 같은 길이 음표가 이어지는 마디는 간격이 고르게 (박 길이가 다르면 비율대로 벌어지므로 건너뛴다) */
        const sameDur = m.every(b => Math.abs(b.d - m[0].d) < 0.01);
        if (m.length >= 3 && mwEst && sameDur) {
          const gaps = [];
          for (let j = 1; j < xs.length; j++) gaps.push(xs[j] - xs[j - 1]);
          const mx = Math.max(...gaps), mn = Math.min(...gaps);
          if (mn > 0 && mx - mn > mwEst * 0.06) bad.gap.push([tag, 'm' + mStart, +mx.toFixed(1), +mn.toFixed(1)]);
        }
        /* 마디 끝에 큰 빈 자리가 남지 않는지 — 음표 오른쪽 잉크에서 마디줄까지
           (2026-12-11d 음표 자리 폭을 실제 머리 크기에 맞게 줄여 마디 안 여백이
            조금 늘었다 — 눈에 띄는 큰 빈 자리만 잡도록 여유를 5 로 둔다) */
        const b1 = bars.filter(b => b.x >= m[m.length - 1].x).shift();
        const b0 = bars.filter(b => b.x <= m[0].x).pop();
        /* 그 음표 길이만큼은 벌어져야 하므로 그만큼은 빈 자리로 봐준다 */
        if (b1 && mwEst) {
          const last2 = m[m.length - 1];
          const got = b1.x - last2.r;
          let allow = ((last2.d / 2) / 4) * mwEst + mwEst * 0.06 - (last2.rh - last2.x);
          if (last2.d < 0.99) allow += mwEst * 0.06 + 6;      /* 갈고리·빔이 마디줄에 닿지 않게 두는 여백 */
          /* 마지막 겹세로줄 — 얇은 줄에서 두꺼운 줄까지의 자리만큼은 원래 빈 자리다 */
          const nx = bars.find(b => b.x > b1.x + 0.5);
          if (nx && nx.cls.indexOf('thick') >= 0 && nx.x - b1.x < 10) allow += nx.x - b1.x;
          /* 마지막 음표 잉크에서 마디줄까지의 빈 자리 — 음표 크기(s)가 커지면 같은 ‘0.3칸’의
             빈 자리도 절대값으로는 커진다. 여유를 반 칸이 아니라 ‘반 칸의 0.35배’로 두어
             눈에 띄는 큰 빈 자리만 잡는다(2026-12-11 s 가 2~3배 커지며 절대값 5 가 너무 엄해졌다). */
          if (got > allow + Math.max(5.0, 0.35 * (+svg.dataset.s || 8))) bad.edge.push([tag, 'm' + mStart, 'right', +got.toFixed(1), +allow.toFixed(1),
            'mw', +mwEst.toFixed(1), 'bar', +b1.x.toFixed(1), 'ink', +last2.r.toFixed(1), 'x', +last2.x.toFixed(1), 'd', last2.d,
            's', +svg.dataset.s, 'vb', +vb.width]);
        }
        if (b0 && mwEst && mStart > 0) {
          const f0 = m[0];
          const got = f0.l - b0.x;
          const allow = ((f0.t + f0.d / 2) / 4) * mwEst + mwEst * 0.06 - (f0.x - f0.l);
          if (got > allow + Math.max(5.0, 0.35 * (+svg.dataset.s || 8))) bad.edge.push([tag, 'm' + mStart, 'left', +got.toFixed(1), +allow.toFixed(1)]);
        }
        /* 마디 첫 음표 — 왼쪽 마디줄과의 사이도 머리 기준으로 본다 */
        mStart++;
      });
      /* 2분음표 고리 — 위아래 벽이 머리 높이의 28% 이상이어야 눈에 보인다 */
      svg.querySelectorAll('path.nhh').forEach(p => {
        ringN++;
        const d = p.getAttribute('d') || '';
        const ms = [...d.matchAll(/A([\d.]+) ([\d.]+)/g)].map(mm => [+mm[1], +mm[2]]);
        if (ms.length < 2) return;
        const o = ms[0];
        const i2 = ms.find((v, idx) => idx > 0 && (v[0] !== o[0] || v[1] !== o[1])) || ms[ms.length - 1];
        const wall = o[1] - i2[1];
        if (!(wall >= o[1] * 0.28)) bad.ring.push([tag, +wall.toFixed(2), +o[1].toFixed(2)]);
      });
    });
  }
  const cut = a => [a.length, a.slice(0, 3)];
  return { sys: sysN, rings: ringN, gap: cut(bad.gap), edge: cut(bad.edge), ring: cut(bad.ring) };
}
"""
    ctx = b.new_context(viewport={'width': 360, 'height': 760}, locale='ko-KR')
    page = ctx.new_page()
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(300)
    page.click('#coverStart')
    page.wait_for_timeout(250)
    sp = page.evaluate(SPACING)
    ng, g = sp['gap']
    check('음표 사이 간격 고르게', ng == 0, '시스템 %d · 고르지 않은 마디 %d %s' % (sp['sys'], ng, g))
    ne, e = sp['edge']
    check('마디 좌우 여백(끝에만 빈 자리 없음)', ne == 0, '어긋난 마디 %d %s' % (ne, e))
    nr, r = sp['ring']
    check('2분음표 고리 두께(머리 보임)', nr == 0, '고리 %d개 중 얇음 %d %s' % (sp['rings'], nr, r))
    ctx.close()

    # 가로 760×360 — 오른쪽 조작 기둥 22~25%, 악보 75~78%, 화면마다 한 마디씩 두 단
    LANDSCAPE = r"""
() => {
  const card = document.getElementById('card'), sw = document.getElementById('scoreWrap');
  const R = e => e.getBoundingClientRect();
  const ctl = card.querySelector('.controls');
  const cr = R(card), sr = R(sw), tr = R(ctl);
  const frac = (a, b) => a / b;
  const sys = [...sw.querySelectorAll('svg.sys')];
  const vis = sys.filter(s => { const r = R(s); return r.top >= sr.top - 2 && r.bottom <= sr.bottom + 2; });
  const inner = sr.width + tr.width + 5;   /* 악보+기둥+사이 */
  return { score: +frac(sr.width, inner).toFixed(3), ctl: +frac(tr.width, inner).toFixed(3),
           sys: sys.length, vis: vis.length,
           sysW: +frac(R(sys[0]).width, sr.width).toFixed(3),
           fill: +(vis.reduce((s, e2) => s + R(e2).height, 0) / sr.height).toFixed(3) };
}
"""
    for (W, H) in [(760, 360), (940, 440)]:
        ctx = b.new_context(viewport={'width': W, 'height': H}, locale='ko-KR')
        page = ctx.new_page()
        page.goto(BASE, wait_until='load')
        page.wait_for_timeout(300)
        page.click('#coverStart')
        page.wait_for_timeout(250)
        page.evaluate("""() => { const P = window.__rb.pages; let i = -1;
            P.forEach((p, k) => { if (p.lesson.no === 9 && p.item.kind === 'song' && i < 0) i = k; });
            window.__rb.go(i); }""")
        page.wait_for_timeout(350)
        L = page.evaluate(LANDSCAPE)
        tag = '가로 %d×%d' % (W, H)
        check('오른쪽 기둥 22~25% · 악보 75~78% ' + tag,
              0.22 <= L['ctl'] <= 0.25 and 0.75 <= L['score'] <= 0.78,
              '악보 %s · 기둥 %s' % (L['score'], L['ctl']))
        check('한 화면에 한 마디씩 두 단 ' + tag,
              L['sys'] == 8 and L['vis'] == 2 and L['sysW'] >= 0.9,
              '단 %d · 보임 %d · 단 폭 %s' % (L['sys'], L['vis'], L['sysW']))
        check('두 단이 악보 칸을 꽉 채움 ' + tag, L['fill'] >= 0.86, str(L['fill']))
        # 2단으로 넘어가면 [2단, 3단], 3단으로 넘어가면 [3단, 4단] — 지금 단이 맨 위, 다음 단이 아래
        W2 = []
        for ci in [1, 2, 3]:
            page.evaluate("i => window.__rb.follow(window.__rb.cur().systems[i].index0)", ci)
            page.wait_for_timeout(800)
            W2.append(page.evaluate("""(i) => {
                const b = document.getElementById('scoreWrap');
                const list = [...b.querySelectorAll('svg.sys')];
                const br = b.getBoundingClientRect();
                const vis = list.map((s, j) => { const r = s.getBoundingClientRect();
                  return (r.top >= br.top - 2 && r.bottom <= br.bottom + 2) ? j : -1; }).filter(j => j >= 0);
                return { cur: i, vis: vis, top: Math.round(b.scrollTop) };
            }""", ci))
        okw = all(sorted(o['vis']) == [min(o['cur'], L['sys'] - 2), min(o['cur'], L['sys'] - 2) + 1] for o in W2)
        check('단을 넘기면 지금 단 + 다음 단 ' + tag, okw, str(W2))
        ctx.close()

    # ── 3. 동작 검사 (360×760) ──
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
