/* ══════════════════════════════════════════════════════════
   박자에 원수갚기 · 악보 그리기
   - 단선 리듬보 / 오선 멜로디 — 한 시스템 = 한두 마디
   - 4분·2분·온음·점4분·점2분·8분·점8분·16분, 셋잇단(8분·4분), 갖가지 쉼표
   - 마디줄은 단선에서는 그은 줄 가운데에 걸치고,
     마디줄·겹세로줄과 음표(머리·기둥·점·갈고리·쉼표)는 절대 겹치지 않는다
   ══════════════════════════════════════════════════════════ */
(function (global) {
  'use strict';

  var W = 360;
  var VB = 360;
  var REST_D = 'M2.6 -14.6L5 -10L-2.6 -4.4L5.2 0.6L-2.8 5.6L2.6 10.2C4.4 11.8 3.6 14.2 -0.8 14.8';
  var CLEF = 'm12.049 3.5296c0.305 3.1263-2.019 5.6563-4.0772 7.7014-0.9349 0.897-0.155 0.148-0.6437 0.594-0.1022-0.479-0.2986-1.731-0.2802-2.11 0.1304-2.6939 2.3198-6.5875 4.2381-8.0236 0.309 0.5767 0.563 0.6231 0.763 1.8382zm0.651 16.142c-1.232-0.906-2.85-1.144-4.3336-0.885-0.1913-1.255-0.3827-2.51-0.574-3.764 2.3506-2.329 4.9066-5.0322 5.0406-8.5394 0.059-2.232-0.276-4.6714-1.678-6.4836-1.7004 0.12823-2.8995 2.156-3.8019 3.4165-1.4889 2.6705-1.1414 5.9169-0.57 8.7965-0.8094 0.952-1.9296 1.743-2.7274 2.734-2.3561 2.308-4.4085 5.43-4.0046 8.878 0.18332 3.334 2.5894 6.434 5.8702 7.227 1.2457 0.315 2.5639 0.346 3.8241 0.099 0.2199 2.25 1.0266 4.629 0.0925 6.813-0.7007 1.598-2.7875 3.004-4.3325 2.192-0.5994-0.316-0.1137-0.051-0.478-0.252 1.0698-0.257 1.9996-1.036 2.26-1.565 0.8378-1.464-0.3998-3.639-2.1554-3.358-2.262 0.046-3.1904 3.14-1.7356 4.685 1.3468 1.52 3.833 1.312 5.4301 0.318 1.8125-1.18 2.0395-3.544 1.8325-5.562-0.07-0.678-0.403-2.67-0.444-3.387 0.697-0.249 0.209-0.059 1.193-0.449 2.66-1.053 4.357-4.259 3.594-7.122-0.318-1.469-1.044-2.914-2.302-3.792zm0.561 5.757c0.214 1.991-1.053 4.321-3.079 4.96-0.136-0.795-0.172-1.011-0.2626-1.475-0.4822-2.46-0.744-4.987-1.116-7.481 1.6246-0.168 3.4576 0.543 4.0226 2.184 0.244 0.577 0.343 1.197 0.435 1.812zm-5.1486 5.196c-2.5441 0.141-4.9995-1.595-5.6343-4.081-0.749-2.153-0.5283-4.63 0.8207-6.504 1.1151-1.702 2.6065-3.105 4.0286-4.543 0.183 1.127 0.366 2.254 0.549 3.382-2.9906 0.782-5.0046 4.725-3.215 7.451 0.5324 0.764 1.9765 2.223 2.7655 1.634-1.102-0.683-2.0033-1.859-1.8095-3.227-0.0821-1.282 1.3699-2.911 2.6513-3.198 0.4384 2.869 0.9413 6.073 1.3797 8.943-0.5054 0.1-1.0211 0.143-1.536 0.143z';

  var SOLFA = { C: '도', D: '레', E: '미', F: '파', G: '솔', A: '라', B: '시' };
  var DIAT = { C: 0, D: 1, E: 2, F: 3, G: 4, A: 5, B: 6 };
  var LET = ['C', 'D', 'E', 'F', 'G', 'A', 'B'];

  /* 마디줄·음표 사이 최소 여백 (SVG 단위) */
  var BAR_GAP = 5;        /* 마디줄 중심 → 악보 잉크 */
  var NOTE_GAP = 3;       /* 음표와 음표 사이 잉크 여백 */

  /* 기둥 길이 (음표 크기 s 의 배수) — 3.4 의 120% = 4.08.
     갈고리·빔도 같은 값을 기둥 끝으로 쓴다. */
  var STEM_MUL = 3.4 * 1.20;

  /* ── 음표 머리 치수 (오선 한 칸 s 의 배수) ──
     오선(5줄)에서는 머리 세로 높이가 한 칸(1.0 s)을 넘지 않아야
     칸에 놓인 음표가 위아래 오선 줄을 덮지 않는다. 서양악보 규격대로
     가로 1.22 s · 세로 0.95 s 의 통통한 타원이 되도록 잡았다(예전 0.775 s 는
     눈에 띄게 작았다). 돌린(-20°) 타원의 세로 지름 = 2·√((rx·sin)² + (ry·cos)²).
     단선 리듬보는 위아래에 줄이 없으므로 훨씬 크고 굵게 — 어르신이 멀리서도
     알아보도록 오선 머리보다 확실히 크게 잡는다. */
  var HEAD_S = { rx: 0.63, ry: 0.45 };     /* 오선: 가로 1.22 s · 세로 0.95 s */
  var HEAD_R = { rx: 0.88, ry: 0.58 };     /* 단선 리듬보: 가로 1.70 s · 세로 1.25 s */
  var HEAD_TILT = 20;      /* 기울기(도) — 오른쪽으로 살짝 기울인다 */
  var STEM_HW = 0.95;      /* 기둥 굵기 1.9 의 절반 (SVG 단위) */
  var HOLE_T = 0.16;       /* 2분음표 테두리(고리) 두께 — 한 칸 s 의 배수 */

  /* ── 점 (점음표·점쉼표) ──
     예전 점은 반지름 0.15 s(오선 1.1) 로 머리에 비해 너무 작아 눈에 띄지 않았다.
     머리 높이(오선 0.95 s · 단선 1.25 s)의 절반 남짓 되도록 키운다 —
     오선 지름 0.49 s · 단선 지름 0.64 s. 머리 오른쪽 끝에서 점 왼쪽 끝까지
     DOT_GAP 만큼 띄워 기둥·머리와 붙지 않게 한다. */
  var DOT_R = { staff: 0.245, rhythm: 0.32 };     /* 점 반지름 — s 의 배수 */
  var DOT_GAP = { staff: 0.20, rhythm: 0.22 };    /* 머리 끝 → 점 왼쪽 끝 */

  function geomOfType(type) { return type === 'staff' ? HEAD_S : HEAD_R; }
  function dotRadius(s, type) { return (type === 'staff' ? DOT_R.staff : DOT_R.rhythm) * s; }

  /* 음표 머리 오른쪽 끝에서 점 오른쪽 끝까지 거리 (중심 기준 가로 폭) */
  function dotRight(s, type) {
    var gap = type === 'staff' ? DOT_GAP.staff : DOT_GAP.rhythm;
    return headHalf(s, geomOfType(type)).w + gap * s + 2 * dotRadius(s, type);
  }

  /* 점의 세로 자리 — 오선은 점이 줄 위에 걸치지 않게
     줄에 놓인 음표는 위 칸으로 살짝 올리고, 칸에 놓인 음표는 그 칸에 그대로 둔다(표준 기보).
     단선 리듬보는 그은 줄 위로 올려 줄과 겹치지 않게 한다. */
  function dotDy(cy, top, s, isR) {
    if (isR) return -0.5 * s;
    var pos = (cy - top) / s;                 /* 0 = 맨 윗줄, 정수면 줄 위, .5 면 칸 */
    return Math.abs(pos - Math.round(pos)) < 0.05 ? -0.5 * s : 0;
  }

  /* 돌린 타원의 가로·세로 반지름 */
  function headHalf(s, G) {
    var a = -HEAD_TILT * Math.PI / 180;
    var c = Math.cos(a), sn = Math.sin(a);
    var rx = G.rx * s, ry = G.ry * s;
    return {
      w: Math.sqrt(rx * rx * c * c + ry * ry * sn * sn),
      h: Math.sqrt(rx * rx * sn * sn + ry * ry * c * c)
    };
  }

  /* 음표 머리에서 기둥이 붙는 x — 머리 오른쪽(위 기둥)·왼쪽(아래 기둥) 모서리 */
  function stemX(cx, up, s, G) {
    var off = headHalf(s, G).w - STEM_HW;
    return cx + (up ? off : -off);
  }

  /* 기둥이 머리에 닿는 y — 머리 테두리에서 시작해 안쪽으로 파고들지 않는다 */
  function headEdgeY(cy, up, s, dx, G) {
    var a = -HEAD_TILT * Math.PI / 180;
    var c = Math.cos(a), sn = Math.sin(a);
    var rx = G.rx * s, ry = G.ry * s;
    var P = 1 / (rx * rx), Q = 1 / (ry * ry);
    var A = P * sn * sn + Q * c * c;
    var B = 2 * dx * sn * c * (P - Q);
    var C = dx * dx * (P * c * c + Q * sn * sn) - 1;
    var disc = B * B - 4 * A * C;
    if (disc < 0) return 0;
    var sq = Math.sqrt(disc);
    var y1 = (-B - sq) / (2 * A), y2 = (-B + sq) / (2 * A);
    var y = up ? Math.min(y1, y2) : Math.max(y1, y2);
    return isNaN(y) ? 0 : y;
  }

  /* 갈고리가 붙는 음표인가 (8분·점8분·16분·셋잇단) */
  function isFlagged(d) {
    return Math.abs(d - 0.5) < 0.02 || Math.abs(d - 0.75) < 0.02 || Math.abs(d - 0.25) < 0.02 ||
      Math.abs(d - 1 / 3) < 0.02 || Math.abs(d - 2 / 3) < 0.02;
  }

  function nameOf(step) {
    var a = 30 + step;
    return LET[((a % 7) + 7) % 7] + Math.floor(a / 7);
  }
  function solfaOf(step) { return SOLFA[nameOf(step)[0]]; }

  /* 박자 숫자 (1 2 3 4 · & · 트 · 렛 · 이 · 아) */
  function beatLabel(t, rest) {
    var base = Math.floor(t + 1e-6);
    var frac = +(t - base).toFixed(4);
    var num;
    if (Math.abs(frac) < 0.02) num = String(base + 1);
    else if (Math.abs(frac - 0.25) < 0.02) num = '이';
    else if (Math.abs(frac - 0.5) < 0.02) num = '&';
    else if (Math.abs(frac - 0.75) < 0.02) num = '아';
    else if (Math.abs(frac - 1 / 3) < 0.02) num = '트';
    else if (Math.abs(frac - 2 / 3) < 0.02) num = '렛';
    else num = String(base + 1);
    return rest ? '(' + num + ')' : num;
  }

  /* 구음 (책의 읽는 법 그대로) */
  function lyricOf(dur, rest, step) {
    if (rest) {
      if (dur >= 2) return '쉼';
      if (dur >= 1) return '쉼';
      if (dur >= 0.7) return '쉼-읏';
      return '읏';
    }
    if (step != null) return solfaOf(step);
    var d = Math.round(dur * 6) / 6;
    if (Math.abs(d - 4) < 0.02) return '따-아-아-아-안';
    if (Math.abs(d - 3) < 0.02) return '따-아-아-안';
    if (Math.abs(d - 2) < 0.02) return '따-아-안';
    if (Math.abs(d - 1.5) < 0.02) return '따-아-아';
    if (Math.abs(d - 1) < 0.02) return '따 안';
    if (Math.abs(d - 2 / 3) < 0.02) return '따';
    if (Math.abs(d - 0.75) < 0.02) return '따-아 디';
    if (Math.abs(d - 0.5) < 0.02) return '따';
    if (Math.abs(d - 1 / 3) < 0.02) return '따';
    if (Math.abs(d - 0.25) < 0.02) return '디';
    return '따';
  }

  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  /* ── 음표 머리 ──
     채운 머리는 기울인 타원, 2분음표는 같은 타원에 안쪽 구멍을 evenodd로 뚫은
     고리(테두리 대신 채움) — 테두리 굵기를 빼지 않아도 되므로 채운 머리와
     같은 크기로 굵게 보인다. 온음표는 기울이지 않은 넓은 타원에
     양옆 벽이 두껍고 위아래가 뾰족한 안쪽 구멍(렌즈 모양)을 뚫는다.
     안쪽은 비어 있어 오선 줄이 머리 가운데로 그대로 지나간다. */
  function head(cx, cy, hollow, s, whole, G) {
    if (whole) {
      var wx = 1.02 * s, wy = 0.47 * s;      /* 바깥 타원 — 한 칸(0.94 s) 안에 드는 납작한 타원 */
      var ix = 0.68 * s, iy = 0.25 * s;      /* 안쪽 렌즈 구멍 */
      var wd = 'M' + (-wx).toFixed(2) + ' 0' +
        'A' + wx.toFixed(2) + ' ' + wy.toFixed(2) + ' 0 1 0 ' + wx.toFixed(2) + ' 0' +
        'A' + wx.toFixed(2) + ' ' + wy.toFixed(2) + ' 0 1 0 ' + (-wx).toFixed(2) + ' 0Z' +
        'M' + (-ix).toFixed(2) + ' 0' +
        'A' + ix.toFixed(2) + ' ' + iy.toFixed(2) + ' 0 0 1 ' + ix.toFixed(2) + ' 0' +
        'A' + ix.toFixed(2) + ' ' + iy.toFixed(2) + ' 0 0 1 ' + (-ix).toFixed(2) + ' 0Z';
      return '<path class="nw" fill-rule="evenodd" transform="translate(' + cx.toFixed(1) + ',' + cy.toFixed(1) + ')" d="' + wd + '"/>';
    }
    var rx = G.rx * s, ry = G.ry * s;
    var tr = 'rotate(-' + HEAD_TILT + ' ' + cx.toFixed(1) + ' ' + cy.toFixed(1) + ')';
    if (hollow) {
      /* 2분음표 — 바깥 타원에서 안쪽 타원을 뚫은 고리 */
      var t = HOLE_T * s;
      var ix2 = Math.max(0.5 * s, rx - t), iy2 = Math.max(0.4 * s, ry - t);
      var ox = -0.12 * t, oy = 0.10 * t;    /* 구멍을 왼쪽 아래로 살짝 밀어 위·오른쪽 벽을 두껍게 */
      function ell(cx0, cy0, ax, ay) {
        return 'M' + (cx0 - ax).toFixed(1) + ' ' + cy0.toFixed(1) +
          'A' + ax.toFixed(1) + ' ' + ay.toFixed(1) + ' 0 1 0 ' + (cx0 + ax).toFixed(1) + ' ' + cy0.toFixed(1) +
          'A' + ax.toFixed(1) + ' ' + ay.toFixed(1) + ' 0 1 0 ' + (cx0 - ax).toFixed(1) + ' ' + cy0.toFixed(1) + 'Z';
      }
      /* 경로 좌표는 머리 중심이 원점 — translate 로 옮긴 뒤 그 자리에서 돌린다 */
      return '<path class="nhh" fill-rule="evenodd" transform="translate(' + cx.toFixed(1) + ',' + cy.toFixed(1) +
        ') rotate(-' + HEAD_TILT + ')" d="' + ell(0, 0, rx, ry) + ell(ox, oy, ix2, iy2) + '"/>';
    }
    return '<ellipse class="nh" cx="' + cx.toFixed(1) + '" cy="' + cy.toFixed(1) +
      '" rx="' + rx.toFixed(2) + '" ry="' + ry.toFixed(2) + '" transform="' + tr + '"/>';
  }

  function stem(cx, cy, up, s, len, G) {
    var x = stemX(cx, up, s, G);
    var y1 = cy + headEdgeY(cy, up, s, x - cx, G);
    var y2 = cy + (up ? -len : len);
    return '<line class="stem" x1="' + x.toFixed(1) + '" y1="' + y1.toFixed(1) + '" x2="' + x.toFixed(1) + '" y2="' + y2.toFixed(1) + '"/>';
  }

  /* ── 쉼표 ──
     4분·8분·16분 쉼표는 Bravura(SMuFL) 글리프를 그대로 쓴다.
     글리프 좌표는 오선 한 칸 = 250 단위, y축은 위가 + 이므로
     scale(s/250, -s/250) 으로 뒤집어 이 앱의 오선 칸(s)에 맞춘다.
     세로 기준은 오선 가운데 줄(단선은 그은 줄)이다. */
  var G_REST_Q = 'M78 -38C94 -58 108 -77 121 -98C123 -102 127 -110 127 -112C127 -113 127 -115 126 -116C124 -120 120 -121 115 -121C111 -121 103 -119 99 -118C94 -118 88 -115 83 -115C40 -115 1 -158 1 -211C1 -261 44 -310 117 -366C125 -372 135 -375 143 -375C150 -375 157 -373 158 -369C159 -366 160 -364 160 -362C160 -353 152 -345 144 -338C131 -338 120 -311 118 -302C115 -294 114 -285 114 -276C114 -245 129 -210 161 -204C166 -203 171 -203 177 -203C206 -203 239 -214 255 -220C256 -220 257 -221 258 -221C261 -222 263 -222 265 -222C268 -222 270 -221 270 -218C270 -206 244 -173 233 -161C195 -115 164 -78 164 -22C164 -18 165 -13 165 -9C169 49 205 97 231 138C234 143 235 148 235 153C235 163 231 172 231 172C231 172 83 348 66 365C61 370 54 373 48 373C38 373 28 366 28 352C28 347 29 342 32 336C36 325 93 274 93 202C93 165 78 122 33 75C23 65 19 54 19 46C19 32 29 22 29 22Z';
  var G_REST_8 = 'M134 107C134 144 104 174 67 174C30 174 0 144 0 107C0 86 12 68 27 56C36 50 45 45 55 43C63 41 72 39 81 39C95 39 109 42 120 46C134 50 143 54 156 61C158 62 160 62 161 62C165 62 166 58 166 53C166 50 166 46 165 42C162 27 90 -172 72 -238C72 -250 95 -251 101 -251C112 -251 126 -249 136 -241C139 -239 237 112 237 112C241 130 246 146 247 151C247 161 237 166 235 167C233 167 230 167 224 163C217 157 167 97 134 97Z';
  var G_REST_16 = 'M208 111C208 149 178 179 140 179C103 179 72 149 72 111C72 91 84 72 100 60C108 54 118 49 128 46C135 44 143 43 152 43C166 43 182 46 194 50C208 54 217 58 230 65C233 66 235 67 237 67C240 67 242 65 242 60C242 57 241 52 239 45C237 37 193 -101 184 -120C176 -139 149 -151 135 -151C136 -147 136 -144 136 -141C136 -103 105 -73 68 -73C30 -73 0 -103 0 -141C0 -161 12 -180 28 -192C36 -198 45 -203 55 -206C63 -208 71 -209 80 -209C94 -209 110 -206 122 -202C136 -198 142 -195 155 -188C157 -188 159 -190 159 -193C159 -194 158 -195 158 -196L63 -479C63 -480 62 -481 62 -482C62 -490 71 -500 93 -500C122 -500 127 -488 131 -477L247 -96C273 -11 292 56 292 56C292 56 317 144 319 157C319 159 320 160 320 161C320 167 312 171 310 172C305 172 302 170 299 168C292 162 242 102 208 101Z';

  function glyphRest(d, x, y, s) {
    var k = s / 250;
    return '<g class="rest"><path d="' + d + '" transform="translate(' + x.toFixed(1) + ',' + y.toFixed(1) +
      ') scale(' + k.toFixed(4) + ',' + (-k).toFixed(4) + ')"/></g>';
  }

  /* 점쉼표의 점 — 점음표의 점과 같은 크기·같은 여백 규칙을 쓴다 */
  function restDot(cx, cy, s, staff) {
    var r = (staff ? DOT_R.staff : DOT_R.rhythm) * s;
    return '<circle class="ndot" cx="' + cx.toFixed(1) + '" cy="' + cy.toFixed(1) + '" r="' + r.toFixed(1) + '"/>';
  }
  function restDotX(right, s, staff) {
    return right + (staff ? DOT_GAP.staff : DOT_GAP.rhythm) * s + (staff ? DOT_R.staff : DOT_R.rhythm) * s;
  }
  /* 점쉼표의 오른쪽 끝까지 (중심 기준) */
  function restDotRight(right, s, staff) {
    return restDotX(right, s, staff) + (staff ? DOT_R.staff : DOT_R.rhythm) * s;
  }

  function restGlyph(cx, cy, dur, s, onStaff) {
    var d = Math.round(dur * 12) / 12;
    if (d >= 3.5) { /* 온쉼표 — 넷째 줄 아래에 매단다 */
      return '<rect class="rest-h" x="' + (cx - 0.75 * s).toFixed(1) + '" y="' + (cy - 1.1 * s).toFixed(1) +
        '" width="' + (1.5 * s).toFixed(1) + '" height="' + (0.55 * s).toFixed(1) + '" rx="' + (0.1 * s).toFixed(1) + '"/>' +
        (d >= 3.9 ? restDot(restDotX(0.75 * s, s, onStaff), cy - 1.42 * s, s, onStaff) : '');
    }
    if (d >= 1.6) { /* 2분쉼표 — 가운데 줄 위에 얹는다 (점2분쉼표는 점을 찍는다) */
      return '<rect class="rest-h" x="' + (cx - 0.75 * s).toFixed(1) + '" y="' + (cy - 0.55 * s).toFixed(1) +
        '" width="' + (1.5 * s).toFixed(1) + '" height="' + (0.55 * s).toFixed(1) + '" rx="' + (0.1 * s).toFixed(1) + '"/>' +
        (Math.abs(d - 3) < 0.02 ? restDot(cx + restDotX(0.75 * s, s, onStaff), cy - 0.5 * s, s, onStaff) : '');
    }
    if (d >= 1.4)  /* 점4분쉼표 */
      return glyphRest(G_REST_Q, cx - 0.54 * s, cy, s) + restDot(cx + restDotX(0.54 * s, s, onStaff), cy - 0.42 * s, s, onStaff);
    if (d >= 0.9)  /* 4분쉼표 */
      return glyphRest(G_REST_Q, cx - 0.54 * s, cy, s);
    if (d >= 0.3)  /* 8분쉼표 (셋잇단 8분쉼표 포함) */
      return glyphRest(G_REST_8, cx - 0.49 * s, cy, s);
    return glyphRest(G_REST_16, cx - 0.64 * s, cy, s);   /* 16분쉼표 */
  }

  function band(x, y, w, h, rx) {
    return '<rect class="band" x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + w.toFixed(1) +
      '" height="' + h.toFixed(1) + '" rx="' + (rx || 7) + '"/>';
  }

  /* 음표 하나가 차지하는 가로 폭 (중심에서 왼쪽/오른쪽) */
  function glyphExtent(c, d, s, type) {
    var L = 1.25 * s + 0.8, R = 1.25 * s + 0.8;   /* 음표 머리 반폭(돌린 타원 + 테두리) */
    var flagged = isFlagged(d);
    var dotted = Math.abs(d - 1.5) < 0.02 || Math.abs(d - 3) < 0.02;
    if (c.rest) {
      var rs = type === 'staff';
      if (d >= 1.6) { L = Math.max(L, 0.85 * s); R = Math.max(R, restDotRight(0.75 * s, s, rs) + 0.5); }   /* 가로 쉼표 · 키운 점 */
      else if (d >= 1.4) { R = Math.max(R, restDotRight(0.54 * s, s, rs) + 0.5); }                         /* 점4분쉼표 */
      else if (d >= 0.9) { L = Math.max(L, 0.6 * s); R = Math.max(R, 0.6 * s); }  /* 4분쉼표 */
      else if (d >= 0.3) { L = Math.max(L, 0.55 * s); R = Math.max(R, 0.55 * s); } /* 8분쉼표 */
      else { L = Math.max(L, 0.7 * s); R = Math.max(R, 0.75 * s); }              /* 16분쉼표 */
    } else {
      if (flagged) R = Math.max(R, 0.95 * s + 5.4);     /* 갈고리 */
      if (dotted) R = Math.max(R, dotRight(s, type) + 0.5);   /* 키운 점 */
      if (type === 'staff' && (c.step <= -2 || c.step >= 8)) {
        L = Math.max(L, 1.72 * s); R = Math.max(R, 1.72 * s);   /* 덧줄 */
      }
    }
    return { L: L, R: R };
  }

  /* ── 한 시스템 그리기 ── */
  /* cells: [{t,dur,step,rest}], opts: {type:'rhythm'|'staff', first, measures, mid, offset} */
  function system(cells, opts) {
    var type = opts.type;
    var first = !!opts.first;
    var nMeas = opts.measures || 2;
    var vbW = opts.vbW || 360;
    var isR = type !== 'staff';
    var s = isR ? 8.2 : 7.6;
    var G = isR ? HEAD_R : HEAD_S;      /* 음표 머리 치수 — 단선은 더 크게 */
    var bw = Math.max(18, Math.round(headHalf(s, G).w * 2 + 5));   /* 박자 칸 밝힘 폭 */
    var melody = opts.melody !== false && type === 'staff';
    var right = vbW - 8;
    var left = isR ? (first ? 37 : 15) : (first ? 46 : 34);
    var mw = (right - left) / nMeas;
    var top, bottom, yline, H, barTop, barBot, ny;
    if (isR) {
      yline = 56;
      top = yline - 4 * s;          /* 23.2 */
      bottom = yline;
      H = 124;
      barTop = yline - 18;
      barBot = yline + 18;
      ny = yline + 34;              /* 박자 숫자·구음 줄 */
    } else {
      /* 오선 악보의 위아래 여백은 기둥이 실제로 뻗는 길이에 맞춰 정한다.
         · 위: 셋잇단 괄호와 '3'이 빔(기둥 끝) 위로 올라갈 자리
         · 아래: 내려간 기둥·갈고리 끝이 박자 숫자와 부딪히지 않을 자리 */
      var tupUp = false;
      cells.forEach(function (c) {
        var d = Math.round(c.dur * 12) / 12;
        if (c.rest) return;
        if (Math.abs(d - 1 / 3) < 0.02 || Math.abs(d - 2 / 3) < 0.02) tupUp = true;
      });
      top = tupUp ? 25 : 14;
      bottom = top + 4 * s;
      yline = bottom;
      ny = bottom + 39;                                  /* 박자 숫자·구음 줄 — 기둥 끝 아래 */
      H = Math.max(118, Math.round(ny + 30));
      barTop = top;
      barBot = bottom;
    }
    var bandH = isR ? 84 : H - 34;
    var body = '';

    /* 오선 / 단선 */
    if (!isR) {
      for (var k = 0; k < 5; k++) {
        body += '<line class="sf-line" x1="8" y1="' + (top + k * s).toFixed(1) +
          '" x2="' + right + '" y2="' + (top + k * s).toFixed(1) + '"/>';
      }
      var kk = (6.6 * s) / 40.77, tx = 7.0, ty = (bottom + 0.4 * s + 8) - 40.77 * kk;
      body += '<g class="sf-clef" transform="translate(' + tx.toFixed(1) + ',' + ty.toFixed(1) + ') scale(' + kk.toFixed(4) + ')"><path d="' + CLEF + '"/></g>';
      if (first) {
        body += '<text class="sf-time" x="33.6" y="' + (top + 2 * s + 0.6) + '" font-size="' + (1.85 * s) + '">4</text>';
        body += '<text class="sf-time" x="33.6" y="' + (top + 4 * s + 0.6) + '" font-size="' + (1.85 * s) + '">4</text>';
      }
    } else {
      body += '<line class="sf-line" x1="8" y1="' + yline + '" x2="' + right + '" y2="' + yline + '"/>';
      if (first) {
        body += '<text class="sf-time" x="' + (left - 19) + '" y="' + (yline - 0.5 * s).toFixed(1) + '" font-size="' + (1.7 * s) + '">4</text>';
        body += '<text class="sf-time" x="' + (left - 19) + '" y="' + (yline + 2.0 * s).toFixed(1) + '" font-size="' + (1.7 * s) + '">4</text>';
      }
    }

    /* 마디줄 — 단선은 줄 가운데를 걸쳐 위아래로 똑같이 뻗는다 */
    var lastIsFinal = opts.last !== false;
    for (var mI = 1; mI <= nMeas; mI++) {
      var bx = left + mw * mI;
      if (mI === nMeas && lastIsFinal) {
        body += '<line class="sf-bar" x1="' + (bx - 7).toFixed(1) + '" y1="' + barTop.toFixed(1) + '" x2="' + (bx - 7).toFixed(1) + '" y2="' + barBot.toFixed(1) + '"/>';
        body += '<line class="sf-bar-thick" x1="' + (bx - 2).toFixed(1) + '" y1="' + barTop.toFixed(1) + '" x2="' + (bx - 2).toFixed(1) + '" y2="' + barBot.toFixed(1) + '"/>';
      } else {
        body += '<line class="sf-bar" x1="' + bx.toFixed(1) + '" y1="' + barTop.toFixed(1) + '" x2="' + bx.toFixed(1) + '" y2="' + barBot.toFixed(1) + '"/>';
      }
    }
    /* 마디 번호 */
    if (opts.measureNo) {
      for (var q = 0; q < nMeas; q++) {
        /* 길어진 기둥·셋잇단 괄호가 닿지 않도록 단선에서는 한 칸 더 위에 */
        body += '<text class="sf-mnum" x="' + (left + mw * q + 2) + '" y="' + (top - (isR ? 8 : 4)).toFixed(1) + '">' + (opts.measureNo + q) + '</text>';
      }
    }

    /* ── 가로 자리 계산 ──
       마디마다 [왼쪽 벽 … 오른쪽 벽] 안에서
       음표 잉크(머리·점·갈고리·덧줄)가 마디줄에 닿지 않게 최소 간격을 지키며 배치한다. */
    var gx = cells.map(function (c) {
      var d = Math.round(c.dur * 12) / 12;
      var e = glyphExtent(c, d, s, type);
      return { c: c, d: d, m: c.m || 0, t: c.t, L: e.L, R: e.R, x: 0 };
    });

    for (var mi = 0; mi < nMeas; mi++) {
      var mine = [];
      for (var i = 0; i < gx.length; i++) if (gx[i].m === mi) mine.push(gx[i]);
      if (!mine.length) continue;
      mine.sort(function (a, b) { return a.t - b.t; });
      var b0 = left + mw * mi, b1 = left + mw * (mi + 1);
      var wallL = (mi === 0 ? left + 1 : b0 + BAR_GAP);
      var wallR = ((mi === nMeas - 1 && lastIsFinal) ? b1 - 7 : b1) - BAR_GAP;
      var n = mine.length;
      var gaps = [], gsum = 0;
      for (i = 1; i < n; i++) {
        var gp = mine[i - 1].R + mine[i].L + NOTE_GAP;
        gaps.push(gp);
        gsum += gp;
      }
      var span = (wallR - mine[n - 1].R) - (wallL + mine[0].L);
      if (gsum > span && gsum > 0) {
        var f = Math.max(0.2, span / gsum);
        for (i = 0; i < gaps.length; i++) gaps[i] *= f;
      }
      var xs = mine.map(function (o, k) { return b0 + (o.t / 4) * (b1 - b0); });
      xs[0] = Math.max(xs[0], wallL + mine[0].L);
      for (i = 1; i < n; i++) xs[i] = Math.max(xs[i], xs[i - 1] + gaps[i - 1]);
      xs[n - 1] = Math.min(xs[n - 1], wallR - mine[n - 1].R);
      for (i = n - 2; i >= 0; i--) xs[i] = Math.min(xs[i], xs[i + 1] - gaps[i]);
      xs[0] = Math.max(xs[0], wallL + mine[0].L);
      for (i = 1; i < n; i++) xs[i] = Math.max(xs[i], xs[i - 1] + gaps[i - 1]);
      for (i = 0; i < n; i++) mine[i].x = xs[i];
    }

    /* 음표들 */
    var heads = [], beams = [];
    var notes = '', lyric = '', nums = '';
    cells.forEach(function (c, i) {
      var gi = (opts.index0 || 0) + i;
      var info = gx[i];
      var cx = info.x;
      var d = info.d;
      var g = '<g class="beat" data-i="' + gi + '">';
      g += band(cx - bw / 2, top - 16, bw, bandH, 6);
      var cy, up = true, hollow = false, count = 0;
      if (!isR) {
        if (c.rest) { cy = bottom - 2 * s; up = true; }
        else { cy = bottom - c.step * (s / 2); up = c.step < 3; }
      } else {
        cy = yline;
        up = true;
      }
      if (c.rest) {
        g += restGlyph(cx, cy, c.dur, s, !isR);
      } else {
        hollow = d >= 1.9 && d < 3.6;
        if (Math.abs(d - 1.5) < 0.02) hollow = false;
        /* 점4분음표는 채운 머리, 점2분음표·온음표는 빈 머리 */
        if (Math.abs(d - 3) < 0.02) hollow = true;
        g += head(cx, cy, hollow, s, Math.abs(d - 4) < 0.02, G);
        if (!isR && c.step <= -2) {
          g += '<line class="sf-ledger" x1="' + (cx - 0.87 * s).toFixed(1) + '" y1="' + cy + '" x2="' + (cx + 0.87 * s).toFixed(1) + '" y2="' + cy + '"/>';
        }
        if (!isR && c.step >= 8) {
          g += '<line class="sf-ledger" x1="' + (cx - 0.87 * s).toFixed(1) + '" y1="' + cy + '" x2="' + (cx + 0.87 * s).toFixed(1) + '" y2="' + cy + '"/>';
        }
        if (Math.abs(d - 4) < 0.02) {
          /* 온음표: 기둥 없음 */
        } else if (Math.abs(d - 2) < 0.02) {
          g += stem(cx, cy, up, s, STEM_MUL * s, G);
        } else if (Math.abs(d - 0.5) < 0.02 || Math.abs(d - 0.75) < 0.02) {
          g += stem(cx, cy, up, s, STEM_MUL * s, G);
          count = 1;
        } else if (Math.abs(d - 0.25) < 0.02) {
          g += stem(cx, cy, up, s, STEM_MUL * s, G);
          count = 2;
        } else if (Math.abs(d - 1 / 3) < 0.02 || Math.abs(d - 2 / 3) < 0.02) {
          g += stem(cx, cy, up, s, STEM_MUL * s, G);
          count = 1;
        } else {
          g += stem(cx, cy, up, s, STEM_MUL * s, G);
        }
        if (Math.abs(d - 1.5) < 0.02 || Math.abs(d - 3) < 0.02) {
          var dr = dotRadius(s, type);
          var ddx = headHalf(s, G).w + (isR ? DOT_GAP.rhythm : DOT_GAP.staff) * s + dr;
          var ddy = dotDy(cy, top, s, isR);
          g += '<circle class="ndot" cx="' + (cx + ddx).toFixed(1) + '" cy="' + (cy + ddy).toFixed(1) + '" r="' + dr.toFixed(1) + '"/>';
        }
        heads.push({ cx: cx, sx: stemX(cx, up, s, G), cy: cy, up: up, count: count, i: gi, dur: d, t: c.t, m: c.m || 0 });
      }
      g += '</g>';
      notes += g;

      /* 박자 숫자·구음 — 이웃 음표와의 실제 간격에 맞춰 크기 조절 */
      var nxt = cells[i + 1] && cells[i + 1].m === c.m ? gx[i + 1] : null;
      var prv = cells[i - 1] && cells[i - 1].m === c.m ? gx[i - 1] : null;
      var gap = 48;
      if (nxt) gap = Math.min(gap, nxt.x - cx);
      if (prv) gap = Math.min(gap, cx - prv.x);
      gap = Math.max(9, gap);
      var lab = beatLabel(c.t, c.rest);
      if (c.rest && gap < 22) lab = lab.replace(/[()]/g, '');
      var lyr = lyricOf(c.dur, c.rest, melody ? c.step : null);
      var fsN = Math.min(16, gap / (Math.max(1, lab.length) * 0.72));
      var fsL = Math.min(17, gap / (Math.max(1, lyr.length) * 0.72));
      fsN = Math.max(7.5, fsN);
      fsL = Math.max(7.5, fsL);
      var labW = lab.length * fsN * 0.55;
      var nx0 = Math.max(cx, 4 + labW / 2);
      nums += '<text class="bnum' + (c.rest ? ' rest-t' : '') + '" x="' + nx0.toFixed(1) + '" y="' + ny +
        '" font-size="' + fsN.toFixed(1) + '">' + esc(lab) + '</text>';
      var lyrW = lyr.length * fsL * 0.52;
      var lx = Math.max(cx, 4 + lyrW / 2);
      lyric += '<text class="lyr' + (c.rest ? ' rest-t' : '') + '" x="' + lx.toFixed(1) + '" y="' + (ny + fsL * 1.18).toFixed(1) + '" font-size="' + fsL.toFixed(1) + '">' +
        esc(lyr) + '</text>';
    });

    /* 빔(8분·16분 묶음) */
    var groups = [], cur = [];
    function tc0(a) { return a[0]; }
    heads.forEach(function (h) {
      var sameBeat = cur.length && h.m === tc0(cur).m && Math.floor(h.t + 1e-6) === Math.floor(tc0(cur).t + 1e-6);
      if (h.count > 0 && (!cur.length || (h.i === cur[cur.length - 1].i + 1 && h.up === cur[0].up && sameBeat))) {
        cur.push(h);
      } else {
        if (cur.length > 1) groups.push(cur);
        cur = h.count > 0 ? [h] : [];
      }
    });
    if (cur.length > 1) groups.push(cur);
    var beamSvg = '';
    groups.forEach(function (grp) {
      var y = grp[0].up ? Math.min.apply(null, grp.map(function (h) { return h.cy; })) - STEM_MUL * s
        : Math.max.apply(null, grp.map(function (h) { return h.cy; })) + STEM_MUL * s;
      beamSvg += '<line class="beam" x1="' + grp[0].sx.toFixed(1) + '" y1="' + y.toFixed(1) + '" x2="' +
        grp[grp.length - 1].sx.toFixed(1) + '" y2="' + y.toFixed(1) + '"/>';
      var sixteen = grp.filter(function (h) { return h.count > 1; });
      if (sixteen.length) {
        var y2 = y + (grp[0].up ? 1.15 * s : -1.15 * s);
        beamSvg += '<line class="beam thin" x1="' + sixteen[0].sx.toFixed(1) + '" y1="' + y2.toFixed(1) + '" x2="' +
          sixteen[sixteen.length - 1].sx.toFixed(1) + '" y2="' + y2.toFixed(1) + '"/>';
      }
    });

    /* 셋잇단 괄호 — 한 시스템의 괄호는 모두 같은 높이.
       길어진 기둥·빔보다 위에 걸리도록 그 시스템에서 가장 높은 기둥 끝을 기준으로 삼는다. */
    var tupY = top - 6;
    if (!isR) {
      var tupTip = Infinity;
      cells.forEach(function (c) {
        var d = Math.round(c.dur * 12) / 12;
        if (c.rest || c.step >= 3) return;
        if (!(Math.abs(d - 1 / 3) < 0.02 || Math.abs(d - 2 / 3) < 0.02)) return;
        tupTip = Math.min(tupTip, bottom - c.step * (s / 2) - STEM_MUL * s);
      });
      if (tupTip < Infinity) tupY = Math.min(top - 6, tupTip - 5);
    }
    var tup = '';
    var tgroups = [];
    var tc = [];
    cells.forEach(function (c, i) {
      var d = Math.round(c.dur * 12) / 12;
      var isT = Math.abs(d - 1 / 3) < 0.02 || Math.abs(d - 2 / 3) < 0.02;
      var sameBeat = tc.length && tc[tc.length - 1].c.m === c.m &&
        Math.floor(tc[tc.length - 1].c.t + 1e-6) === Math.floor(c.t + 1e-6);
      if (isT && (!tc.length || sameBeat)) tc.push({ i: i, c: c });
      else { if (tc.length >= 2) tgroups.push(tc); tc = isT ? [{ i: i, c: c }] : []; }
    });
    if (tc.length >= 2) tgroups.push(tc);
    tgroups.forEach(function (grp) {
      var x0 = gx[grp[0].i].x - 6;
      var x1 = gx[grp[grp.length - 1].i].x + 6;
      tup += '<path class="tup-br" d="M' + x0.toFixed(1) + ' ' + (tupY + 4) + ' L' + x0.toFixed(1) + ' ' + tupY +
        ' L' + x1.toFixed(1) + ' ' + tupY + ' L' + x1.toFixed(1) + ' ' + (tupY + 4) + '"/>';
      tup += '<text class="tup-n" x="' + ((x0 + x1) / 2).toFixed(1) + '" y="' + (tupY - 2) + '">3</text>';
    });

    var svg = '<svg class="sys" viewBox="0 0 ' + vbW + ' ' + H + '" role="img" aria-label="악보">' +
      body + notes + beamSvg + tup + nums + lyric + '</svg>';
    return { svg: svg, height: H };
  }

  global.RBScore = { system: system, nameOf: nameOf, solfaOf: solfaOf, W: W };
})(window);
