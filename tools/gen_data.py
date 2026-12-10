# -*- coding: utf-8 -*-
"""book.json → data.js (웹앱용)"""
import json

B = json.load(open('work/beat-practice-web-extract/book.json'))
PARTS = [(1, '제1부', '박자의 기초', '한 박, 두 박, 반 박. 손뼉과 발로 박을 세는 힘을 기릅니다.'),
         (2, '제2부', '음정 넣어 불기', '배운 리듬에 음정을 얹어 노래하듯 붑니다.'),
         (3, '제3부', '점음표 리듬', '점 하나로 길게-짧게 흔드는 리듬을 익힙니다.'),
         (4, '제4부', '셋잇단음표', '한 박·두 박을 셋으로 나누는 셋잇단을 익힙니다.'),
         (5, '제5부', '에튜드와 심화', '8마디 에튜드로 배운 리듬을 한 곡에 모읍니다.'),
         (6, '제6부', '총정리', '1~20과의 모든 리듬을 8마디 곡으로 총정리합니다.')]


def cell(c):
    return {'t': round(c['t'], 4), 'd': round(c['dur'], 4),
            's': None if c['rest'] else c.get('step', 2)}


def item(ex, kind):
    measures = {}
    for s in ex['systems']:
        for c in s['cells']:
            measures.setdefault(c['m'], []).append(cell(c))
    ms = [measures[k] for k in sorted(measures)]
    typ = ex['systems'][0]['kind'] if ex.get('systems') else 'rhythm'
    return {'kind': kind, 'type': typ, 'no': ex.get('no', ''), 'title': ex.get('title', ''),
            'sub': ex.get('sub', ''), 'tempo': ex.get('tempo', '♩ = 60'),
            'guide': ex.get('guide', ''), 'tip': ex.get('tip', ''),
            'measures': ms}


lessons = []
for L in B:
    stages = []
    for st in L['stages']:
        items = [item(ex, 'ex') for ex in st['exercises']]
        items += [item(so, 'song') for so in st['songs']]
        if not items:
            continue
        stages.append({'label': st['label'], 'name': st['name'], 'desc': st['desc'], 'items': items})
    if L['songs']:
        stages.append({'label': '응용 연주곡', 'name': '아는 노래 불기',
                       'desc': '이 과에서 배운 리듬으로 세계 민요·동요와 옛 팝송을 불어 봅니다.',
                       'items': [item(so, 'song') for so in L['songs']]})
    lessons.append({'no': L['no'], 'title': L['title'], 'sub': L['subtitle'],
                    'part': L['part'][0] if L['part'] else 1,
                    'intro': [x for x in L['intro'] if x][:4],
                    'memo': L.get('memo', ''), 'stages': stages})

data = {'parts': [{'no': p[0], 'label': p[1], 'title': p[2], 'desc': p[3],
                   'lessons': [l['no'] for l in lessons if l['part'] == p[0]]} for p in PARTS],
        'lessons': lessons}

n_ex = sum(1 for l in lessons for st in l['stages'] for it in st['items'] if it['kind'] == 'ex')
n_song = sum(1 for l in lessons for st in l['stages'] for it in st['items'] if it['kind'] == 'song')
n_meas = sum(len(it['measures']) for l in lessons for st in l['stages'] for it in st['items'])
n_cells = sum(len(m) for l in lessons for st in l['stages'] for it in st['items'] for m in it['measures'])
print('lessons', len(lessons), 'exercises', n_ex, 'songs', n_song, 'measures', n_meas, 'cells', n_cells)

js = 'window.RB_DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
open('work/beat-practice-web/data.js', 'w').write(js)
print('data.js bytes', len(js))
