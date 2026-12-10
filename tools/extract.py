# -*- coding: utf-8 -*-
"""『박자에 원수갚기 · 시니어 큰 글씨판』(142쪽) → 웹앱 데이터 추출.

책의 벡터 도형(오선/단선, 음표 머리)과 글자(박자 숫자·구음)를 함께 읽어
모든 연습·응용곡을 '마디·박 위치'로 되살린다.
"""
import json
import re
import pymupdf

SRC = 'books/박자에-원수갚기-시니어큰글씨판.pdf'
NUM_RE = re.compile(r'^\(?(\d|&|트|렛|이|아)\)?$')
DIGIT_RE = re.compile(r'^\(?(\d)\)?$')

OFF = {'&': 0.5, '트': 1 / 3, '렛': 2 / 3, '이': 0.25, '아': 0.75}


def clean(s):
    return s.replace('\xa0', ' ').replace('\u0000', '').strip()


def spans_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = clean(s['text'])
                if not t:
                    continue
                out.append(dict(x=s['bbox'][0], y=s['bbox'][1], x1=s['bbox'][2], y1=s['bbox'][3],
                                size=s['size'], font=s['font'], text=t,
                                cx=(s['bbox'][0] + s['bbox'][2]) / 2))
    return out


def drawings_of(page):
    out = []
    for it in page.get_drawings():
        r = it['rect']
        out.append(dict(kind=it['type'], x0=r.x0, y0=r.y0, x1=r.x1, y1=r.y1,
                        w=r.width, h=r.height, fill=it.get('fill'), first=it['items'][0][0]))
    return out


def systems_of(draws):
    hlines = [d for d in draws if d['kind'] == 's' and d['w'] > 250 and d['h'] < 1.2]
    hlines.sort(key=lambda d: d['y0'])
    staffs = []
    used = set()
    for i in range(len(hlines)):
        if i in used:
            continue
        d = hlines[i]
        group = [d]
        j = i + 1
        while j < len(hlines) and len(group) < 5:
            nx = hlines[j]
            if abs(nx['x0'] - d['x0']) < 2 and abs(nx['y0'] - (group[-1]['y0'] + 8.6)) < 1.2:
                group.append(nx)
                used.add(j)
            else:
                break
            j += 1
        if len(group) == 5:
            staffs.append(dict(kind='staff', top=group[0]['y0'], bottom=group[-1]['y0'],
                               x0=group[0]['x0'], x1=group[0]['x1'],
                               sp=(group[-1]['y0'] - group[0]['y0']) / 4))
        else:
            staffs.append(dict(kind='rhythm', top=d['y0'], bottom=d['y0'],
                               x0=d['x0'], x1=d['x1'], sp=0))
    zero = [d for d in draws if d['kind'] == 's' and d['w'] < 1.5 and d['h'] < 1.5]
    vert = [d for d in draws if d['kind'] == 's' and d['w'] < 1.5 and d['h'] >= 1.5]
    for s in staffs:
        if s['kind'] == 'staff':
            full = 4 * s['sp']
            xs = [round(b['x0'], 1) for b in vert if b['h'] >= full - 1.0 and abs(b['y0'] - s['top']) < 4]
        else:
            xs = [round(b['x0'], 1) for b in zero if abs(b['y0'] - s['top']) < 1.5]
            xs += [round(b['x0'], 1) for b in vert if b['h'] > 20 and s['top'] - 6 < b['y0'] < s['top'] + 6]
        s['bars'] = sorted(set(xs))
    staffs = [s for s in staffs if s['x1'] - s['x0'] > 300]
    # 오선 바로 위의 긴 가로줄(제목 밑줄 등)은 시스템이 아니다
    keep = []
    for s in staffs:
        if s['kind'] == 'rhythm':
            if any(o['kind'] == 'staff' and 0 < o['top'] - s['top'] < 95 for o in staffs):
                continue
        keep.append(s)
    return keep


def heads_of(draws, sys):
    out = []
    for d in draws:
        if d['kind'] not in ('f', 'fs') or d['first'] != 'c':
            continue
        if not (8.5 < d['w'] < 13.5 and 7.0 < d['h'] < 11.5):
            continue
        cy = (d['y0'] + d['y1']) / 2
        cx = (d['x0'] + d['x1']) / 2
        if sys['kind'] == 'staff':
            if not (sys['top'] - 26 < cy < sys['bottom'] + 26):
                continue
            step = round((sys['bottom'] - cy) / (sys['sp'] / 2))
        else:
            if not (sys['top'] - 26 < cy < sys['top'] + 26):
                continue
            step = 2
        stem = False
        for v in draws:
            if v['kind'] == 's' and v['w'] < 1.5 and v['h'] >= 8:
                if abs(v['x0'] - (cx + 4.5)) < 3.5 and (cy - 34 < v['y0'] < cy + 3 or cy - 3 < v['y1'] < cy + 34):
                    stem = True
                    break
        # 점(dot): 머리 오른쪽 작은 채운 원
        dot = False
        for v in draws:
            if v['kind'] == 'f' and v['first'] == 'c' and v['w'] < 4.5 and v['h'] < 4.5:
                if 6 < (v['x0'] + v['x1']) / 2 - cx < 18 and abs((v['y0'] + v['y1']) / 2 - cy) < 9:
                    dot = True
                    break
        out.append(dict(cx=cx, cy=cy, step=step, hollow=(d['kind'] == 'fs'), stem=stem, dot=dot))
    out.sort(key=lambda h: h['cx'])
    return out


def cells_of(sys, spans, heads):
    lo = sys['top'] if sys['kind'] == 'rhythm' else sys['bottom']
    band = [s for s in spans if lo + 1 < s['y'] < lo + 62 and 9.4 <= s['size'] <= 16.5]
    toks = [s for s in band if NUM_RE.match(s['text'])]
    if not toks:
        return None
    nums = sorted(toks, key=lambda s: s['x'])
    ny = nums[0]['y']
    lyrics = []
    for s in sorted(band, key=lambda s: s['y']):
        if s['y'] > ny + 8:
            lyrics.append(s)
            break
    lyrics = [s for s in band if abs(s['y'] - (lyrics[0]['y'] if lyrics else ny + 20)) < 4]

    mid = (sys['x0'] + sys['x1']) / 2

    def measure_of(x):
        return 0 if x < mid else 1

    cells = []
    rests = [s for s in spans if 'Leipzig' in s['font'] and lo - 4 < s['y'] < lo + 80]
    for s in nums:
        m = measure_of(s['cx'])
        lab = s['text']
        inner = lab.strip('()')
        head = None
        for h in heads:
            if abs(h['cx'] - s['cx']) < 15 and (head is None or abs(h['cx'] - s['cx']) < abs(head['cx'] - s['cx'])):
                head = h
        rg = None
        for r in rests:
            if abs(r['cx'] - s['cx']) < 15 and (rg is None or abs(r['cx'] - s['cx']) < abs(rg['cx'] - s['cx'])):
                rg = r
        rcode = None
        if rg is not None:
            rcode = ord(rg['text'][0]) if rg['text'] else None
        ax = head['cx'] if head else (rg['cx'] if rg else s['cx'])
        cells.append(dict(m=m, cx=s['cx'], anchor_x=ax, label=lab, inner=inner, head=head, rg=rg,
                          anchor=(int(inner) if DIGIT_RE.match(lab) else None)))

    # 기울기는 마디 안 기준점(정수 박 라벨) 사이 간격의 중앙값
    slopes = []
    for m in (0, 1):
        pts = sorted([(c['anchor_x'], c['m'] * 4 + c['anchor'] - 1) for c in cells if c['anchor'] and c['m'] == m])
        for (x1, t1), (x2, t2) in zip(pts, pts[1:]):
            if x2 - x1 > 20 and t2 - t1 > 0.5:
                slopes.append((t2 - t1) / (x2 - x1))
    slopes.sort()
    b = slopes[len(slopes) // 2] if slopes else 1 / 55.7
    params = {}
    for m in (0, 1):
        pts = [(c['anchor_x'], c['m'] * 4 + c['anchor'] - 1) for c in cells if c['anchor'] and c['m'] == m]
        if pts:
            a = sum(t - b * x for x, t in pts) / len(pts)
            params[m] = (b, a)
        else:
            params[m] = (b, None)
    # 기준점이 하나도 없는 마디: 앞 마디 끝을 이어 붙인다
    for m in (0, 1):
        bb, aa = params[m]
        if aa is None:
            cs = sorted([c for c in cells if c['m'] == m], key=lambda c: c['anchor_x'])
            if cs:
                prev_a = params[1 - m][1]
                if prev_a is not None:
                    # 다른 마디 기준으로 위치를 추정
                    a0 = prev_a + (4 * (m - (1 - m))) * 1.0
                    a0 = prev_a + (m - (1 - m)) * 4
                    a = a0
                else:
                    a = m * 4 - bb * cs[0]['anchor_x']
            else:
                a = m * 4
            params[m] = (bb, a)
    for c in cells:
        bb, aa = params[c['m']]
        raw = aa + bb * c['anchor_x']
        frac = OFF.get(c['inner'], 0.0)
        c['t'] = float(round(raw - frac)) + frac
        c['tlocal'] = c['t'] - c['m'] * 4
    cells.sort(key=lambda c: (c['m'], c['t']))
    for i, c in enumerate(cells):
        nxt = cells[i + 1]['t'] if i + 1 < len(cells) else None
        end = nxt if nxt is not None else c['m'] * 4 + 4
        c['dur'] = round((end - c['t']) * 12) / 12.0
    # 마디 끝 칸: 음표 모양/쉼표 글리프로 실제 길이를 확인하고 남는 박은 쉼으로 채운다
    REST_DUR = {0xE4E3: 4.0, 0xE4E4: 2.0, 0xE4E5: 1.0, 0xE4E6: 0.5, 0xE4E7: 0.25}
    extra = []
    for i, c in enumerate(cells):
        last_in_measure = i + 1 >= len(cells) or cells[i + 1]['m'] != c['m']
        if not last_in_measure:
            continue
        is_rest = c['label'].startswith('(') or c['rg'] is not None
        base = None
        if is_rest and c['rg'] is not None and c['rg']['text']:
            base = REST_DUR.get(ord(c['rg']['text'][0]))
        elif not is_rest and c['head'] is not None:
            h = c['head']
            if h['hollow']:
                base = 2.0 if h['stem'] else 4.0
            else:
                base = 1.0
            if h['dot']:
                base = base * 1.5
        if base and base < c['dur'] - 0.01:
            rest_t = c['t'] + base
            extra.append(dict(m=c['m'], t=rest_t, tlocal=rest_t - c['m'] * 4,
                              dur=round((c['m'] * 4 + 4 - rest_t) * 12) / 12.0,
                              label='', rest=True, step=None, lyric=None, rcode=None, implicit=True))
            c['dur'] = base
    cells.extend(extra)
    cells.sort(key=lambda c: (c['m'], c['t']))
    out = []
    for c in cells:
        if c.get('implicit'):
            out.append(dict(m=c['m'], t=c['tlocal'], dur=c['dur'], label='', rest=True,
                            step=None, lyric=None, rcode=None))
            continue
        is_rest = c['label'].startswith('(') or c['rg'] is not None
        if not is_rest:
            for l in lyrics:
                if abs(l['cx'] - c['anchor_x']) < 20 and l['text'] in ('쉼', '읏', '쉼읏'):
                    is_rest = True
        cell = dict(m=c['m'], t=c['tlocal'], dur=c['dur'], label=c['label'], rest=is_rest)
        lyr = None
        for l in lyrics:
            if abs(l['cx'] - c['cx']) < 34 and l['text'] not in ('쉼', '읏', '쉼읏'):
                lyr = l['text']
                break
        cell['lyric'] = lyr
        cell['rcode'] = rcode
        if not is_rest:
            cell['step'] = c['head']['step'] if c['head'] else 2
            cell['hollow'] = c['head']['hollow'] if c['head'] else False
            cell['stem'] = c['head']['stem'] if c['head'] else False
            cell['noh'] = c['head'] is None
        out.append(cell)
    return out


def main():
    doc = pymupdf.open(SRC)
    data = []
    for pno in range(doc.page_count):
        page = doc[pno]
        spans = spans_of(page)
        draws = drawings_of(page)
        syss = sorted(systems_of(draws), key=lambda s: s['top'])
        entry = dict(page=pno + 1, systems=[])
        for s in syss:
            cells = cells_of(s, spans, heads_of(draws, s))
            if cells is None:
                continue
            entry['systems'].append(dict(kind=s['kind'], y=s['top'], cells=cells))
        data.append(entry)
    json.dump(data, open('work/beat-practice-web-extract/systems.json', 'w'), ensure_ascii=False, indent=1)
    print('pages', len(data), 'systems', sum(len(d['systems']) for d in data))


if __name__ == '__main__':
    main()
