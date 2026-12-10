# -*- coding: utf-8 -*-
"""systems.json + 책 글자 → book.json (21과 전체 구조)"""
import json
import re
import pymupdf

SRC = 'books/박자에-원수갚기-시니어큰글씨판.pdf'
SYS = json.load(open('work/beat-practice-web-extract/systems.json'))

PART_PAGES = {7: 1, 39: 2, 53: 3, 77: 4, 99: 5, 129: 6}
LESSON_PAGES = {8: 1, 12: 2, 17: 3, 23: 4, 27: 5, 32: 6, 40: 7, 46: 8, 54: 9, 59: 10,
                64: 11, 69: 12, 78: 13, 83: 14, 88: 15, 93: 16, 100: 17, 107: 18,
                114: 19, 121: 20, 130: 21}
PART_TITLES = {1: '박자의 기초', 2: '음정 넣어 불기', 3: '점음표 리듬', 4: '셋잇단음표',
               5: '에튜드와 심화', 6: '총정리'}


def clean(s):
    return s.replace('\xa0', ' ').replace('\u0000', '').strip()


def spans(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                t = clean(s['text'])
                if not t:
                    continue
                out.append(dict(x=s['bbox'][0], y=s['bbox'][1], x1=s['bbox'][2],
                                size=round(s['size'], 1), font=s['font'], text=t))
    return out


def page_events(sp):
    ev = []
    for s in sp:
        t = s['text']
        y = s['y']
        if s['size'] <= 7 or 'Leipzig' in s['font']:
            continue
        m = re.match(r'^(\d+)과(\S.*)?$', t)
        if m and s['size'] >= 14.5:
            ev.append(('lesson', y, int(m.group(1)), t))
            continue
        if s['size'] >= 20:
            ev.append(('lessonTitle', y, None, t))
            continue
        m = re.match(r'^(\d+)단계$', t)
        if m and s['size'] < 12:
            ev.append(('stage', y, int(m.group(1)), t))
            continue
        if t.startswith('연습') and s['size'] >= 12.5:
            ev.append(('ex', y, None, t))
            continue
        m = re.match(r'^응용\s*(\d)$', t)
        if m and s['size'] < 13:
            ev.append(('song', y, int(m.group(1)), t))
            continue
        if t == '기억하세요':
            ev.append(('memo', y, None, t))
            continue
        if t.startswith('TIP'):
            ev.append(('tip', y, None, t))
            continue
        if '스스로 점검' in t:
            ev.append(('selfcheck', y, None, t))
            continue
    ev.sort(key=lambda e: e[1])
    return ev


def near(sp, y, sizes, maxdy=30, xmin=None, xmax=None, back=0):
    best = None
    for s in sp:
        if round(s['size'], 1) not in sizes:
            continue
        dy = s['y'] - y
        if -back <= dy <= maxdy:
            if xmin is not None and s['x'] < xmin - 1:
                continue
            if xmax is not None and s['x'] > xmax:
                continue
            if best is None or abs(dy) < abs(best['y'] - y):
                best = s
    return best


def build():
    doc = pymupdf.open(SRC)
    lessons = []
    cur = None
    cur_stage = cur_ex = cur_song = None
    for pno in range(8, 143):
        sp = spans(doc[pno - 1])
        systems = SYS[pno - 1]['systems']
        ev = page_events(sp)
        if pno in LESSON_PAGES:
            no = LESSON_PAGES[pno]
            comb = None
            for s in sp:
                if s['size'] >= 20 and s['y'] < 150:
                    comb = s
                    break
            title = subtitle = ''
            lspan = None
            for s in sp:
                m = re.match(r'^(\d+)과', s['text'])
                if m and int(m.group(1)) == no and 14 <= s['size'] < 20:
                    lspan = s
                    break
            if comb:
                mm = re.match(r'^(\d+)과\s*(.*)$', comb['text'])
                title = mm.group(2).strip() if mm else comb['text']
            if lspan:
                sub = [s for s in sp if abs(s['y'] - lspan['y']) < 18 and 10.5 < s['size'] < 14]
                subtitle = sub[-1]['text'] if sub else ''
            cur = dict(no=no, title=title, subtitle=subtitle, pages=[pno], intro=[], stages=[],
                       memo='', songs=[], selfcheck=[], part=None)
            for part, p in PART_PAGES.items():
                if pno >= part:
                    cur['part'] = [p, PART_TITLES[p]]
            first_stage = min([e[1] for e in ev if e[0] in ('stage', 'ex', 'song')] or [9999])
            intro = []
            for s in sp:
                if 10.5 <= s['size'] <= 13.0 and 130 < s['y'] < first_stage - 4:
                    if s['text'].startswith(('□', '1.', '2.', '3.', '4.', 'TIP')):
                        continue
                    intro.append(s['text'])
            cur['intro'] = intro[:6]
            lessons.append(cur)
            cur_stage = cur_ex = cur_song = None
        if cur is None:
            continue
        items = [(e[0], e[1], e[2], e[3]) for e in ev] + [('sys', s['y'], None, s) for s in systems]
        items.sort(key=lambda e: e[1])
        for kind, y, num, payload in items:
            if kind == 'stage':
                name = near(sp, y, {12.6, 13.0, 12.4, 12.5}, 8)
                desc = near(sp, y, {11.8, 11.0, 11.2}, 32)
                nm = name['text'] if name else ''
                nm = re.sub(r'\s*(새\s*음:.*)$', '', nm).strip()
                cur_stage = dict(label=payload, name=nm,
                                 desc=desc['text'] if desc else '', exercises=[], songs=[], systems=[])
                cur['stages'].append(cur_stage)
                cur_ex = cur_song = None
            elif kind == 'ex':
                m = re.match(r'^연습\s*(\S+)\s*·\s*(.+)$', payload)
                no = ('연습 ' + m.group(1)) if m else payload
                title = m.group(2) if m else payload
                desc = near(sp, y, {11.8, 11.0, 11.2}, 30)
                cur_ex = dict(no=no, title=title, guide=desc['text'] if desc else '', tip='', systems=[])
                if cur_stage is None:
                    cur_stage = dict(label='', name='', desc='', exercises=[], songs=[], systems=[])
                    cur['stages'].append(cur_stage)
                cur_stage['exercises'].append(cur_ex)
                cur_song = None
            elif kind == 'song':
                t = near(sp, y, {16.0, 15.5, 17.5, 16.5}, 8, back=6)
                sub = near(sp, y, {11.2, 11.0, 11.4, 11.6}, 12, xmin=(t['x1'] if t else 60), back=6)
                tempo = near(sp, y, {11.4, 11.2, 11.0, 10.8}, 14, xmin=380, back=6)
                guide = near(sp, y, {10.8, 11.0, 10.6}, 48, back=0) if False else near(sp, y + 16, {10.8, 11.0, 10.6}, 40)
                cur_song = dict(no=payload, title=t['text'] if t else '', sub=sub['text'] if sub else '',
                                tempo=tempo['text'] if tempo else '♩ = 60',
                                guide=guide['text'] if guide else '', tip='', systems=[])
                cur['songs'].append(cur_song)
                cur_ex = None
            elif kind == 'memo':
                txt = [s['text'] for s in sp if s['size'] in (12.0, 12.5) and 0 < s['y'] - y < 45]
                cur['memo'] = ' '.join(txt)
            elif kind == 'tip':
                txt = payload + ' ' + ' '.join([s['text'] for s in sp
                                                if -2 < s['y'] - y < 10 and s['size'] < 12 and s['x'] > 60
                                                and s['text'] != payload])
                if cur_song is not None:
                    cur_song['tip'] = clean(cur_song['tip'] + ' ' + txt)
                elif cur_ex is not None:
                    cur_ex['tip'] = clean(txt)
            elif kind == 'selfcheck':
                cur['selfcheck'] = [s['text'] for s in sp
                                    if s['size'] in (11.5, 12.0) and 0 < s['y'] - y < 70
                                    and not s['text'].startswith('□')]
            elif kind == 'sys':
                target = cur_song if cur_song is not None else cur_ex
                if target is None:
                    target = cur_stage
                if not isinstance(target, dict) or 'systems' not in target:
                    continue
                base = len(target['systems']) * 2
                cells = [dict(m=c['m'] + base, t=c['t'], dur=c['dur'], rest=c['rest'],
                              step=c.get('step'), label=c['label']) for c in payload['cells']]
                target['systems'].append(dict(kind=payload['kind'], cells=cells))

    for L in lessons:
        for st in L['stages']:
            if not st['exercises'] and st.get('systems'):
                st['exercises'].append(dict(no='', title=st['name'], guide=st['desc'], tip='',
                                            systems=st['systems']))
                st['systems'] = []
        L['stages'] = [st for st in L['stages'] if st['exercises'] or st['songs']]
    json.dump(lessons, open('work/beat-practice-web-extract/book.json', 'w'), ensure_ascii=False, indent=1)
    print('lessons', len(lessons))
    for L in lessons:
        n_ex = sum(len(st['exercises']) for st in L['stages'])
        n_sys = sum(len(ex['systems']) for st in L['stages'] for ex in st['exercises']) + \
            sum(len(s['systems']) for s in L['songs'])
        print('%2d과 %-22s 부%d 단계%d 연습%d 곡%d 시스템%d' % (
            L['no'], L['title'][:20], L['part'][0] if L['part'] else 0,
            len(L['stages']), n_ex, len(L['songs']), n_sys))


if __name__ == '__main__':
    build()
