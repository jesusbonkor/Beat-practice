#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""자료 완전성 검사 — data.js가 교재 6부 21과를 빠짐없이 담았는지.

책(『박자에 원수갚기 · 시니어 큰 글씨판』 142쪽)에서 직접 확인한 값을 기대값으로 둔다.
"""
import json
import re
import sys

SRC = 'data.js'
fails, notes = [], []


def check(tag, ok, msg=''):
    notes.append(('OK  ' if ok else '!!  ') + '[%s] %s' % (tag, msg))
    if not ok:
        fails.append('%s: %s' % (tag, msg))


s = open(SRC, encoding='utf-8').read()
data = json.loads(s[s.index('=') + 1:].strip().rstrip(';'))
L = data['lessons']

# ── 1. 뼈대
check('부', len(data['parts']) == 6, '6부 (실제 %d)' % len(data['parts']))
check('과', len(L) == 21, '21과 (실제 %d)' % len(L))
check('과번호', [x['no'] for x in L] == list(range(1, 22)), '1~21과 차례')
names = [x['title'] for x in L]
expect_titles = ['한 박 익히기', '두 박 익히기', '섞어서 익히기', '한 박 나누기', '반 박 쉬기',
                 '종합 연습', '음정 넣어 불기', '음정 넣어 불기', '점 하나의 비밀', '거꾸로 점리듬',
                 '점음표 멜로디', '점8분음표', '셋잇단음표', '4분음표 셋잇단', '셋잇단 종합 연습',
                 '셋잇단 멜로디 종합', '에튜드', '에튜드', '에튜드', '8분 리듬 심화', '총정리']
for i, (got, want) in enumerate(zip(names, expect_titles), 1):
    check('%d과 제목' % i, got == want, '%r (기대 %r)' % (got, want))

part_lessons = {p['no']: p['lessons'] for p in data['parts']}
check('부 편성', part_lessons == {1: [1, 2, 3, 4, 5, 6], 2: [7, 8], 3: [9, 10, 11, 12],
                               4: [13, 14, 15, 16], 5: [17, 18, 19, 20], 6: [21]},
      str(part_lessons))

items = [it for x in L for st in x['stages'] for it in st['items']]
exs = [i for i in items if i['kind'] == 'ex']
songs = [i for i in items if i['kind'] == 'song']
check('연습 수', len(exs) == 139, '%d개' % len(exs))
check('응용곡 수', len(songs) == 42, '%d곡 (21과 × 2)' % len(songs))

# ── 2. 마디·박 완전성
prob = []
for x in L:
    for st in x['stages']:
        for it in st['items']:
            if not it['measures']:
                prob.append((x['no'], it['title'], 'empty'))
            for mi, m in enumerate(it['measures']):
                m = sorted(m, key=lambda c: c['t'])
                if abs(m[0]['t']) > 0.01:
                    prob.append((x['no'], it['title'], mi, 'start %.2f' % m[0]['t']))
                for a, b in zip(m, m[1:]):
                    if abs(a['t'] + a['d'] - b['t']) > 0.02:
                        prob.append((x['no'], it['title'], mi, 'gap %.2f+%.2f' % (a['t'], a['d'])))
                if abs(m[-1]['t'] + m[-1]['d'] - 4) > 0.02:
                    prob.append((x['no'], it['title'], mi, 'end %.2f' % (m[-1]['t'] + m[-1]['d'])))
check('마디 채움', not prob, '빈틈·겹침 %d건 %s' % (len(prob), prob[:4]))

check('마디 수', sum(len(i['measures']) for i in items) == 774,
      '%d마디' % sum(len(i['measures']) for i in items))
check('음 수', sum(len(m) for i in items for m in i['measures']) == 3871,
      '%d개' % sum(len(m) for i in items for m in i['measures']))

# 8마디 곡(에튜드·총정리)은 8마디인지
long_items = [i for i in items if len(i['measures']) == 8]
check('8마디 곡', len(long_items) == 66, '%d개 (응용곡 42 + 17~20과 연습 16 + 21과 연습 8)' % len(long_items))
check('2마디 연습', all(len(i['measures']) in (2, 4, 8) for i in items), '모든 항목 2·4·8마디')


def by_title(t):
    for i in items:
        if i['title'] == t:
            return i
    return None


def notes_of(it):
    return [(c['t'], c['d'], c['s']) for m in it['measures'] for c in sorted(m, key=lambda c: c['t'])]


# ── 3. 책과 대조한 표본
it = by_title('한 박씩 고르게')
check('1과 1-1', notes_of(it) == [(i % 4, 1.0, 2) for i in range(8)],
      str(notes_of(it))[:80])

it = by_title('섞어서')
want = [(0, 1, 2), (1, 1, 2), (2, 1, None), (3, 1, 2), (0, 1, None), (1, 1, 2), (2, 1, 2), (3, 1, 2)]
check('1과 2-3 섞어서', notes_of(it) == [(t, d, s) for t, d, s in
                                    [(a, b, c) for a, b, c in want]], str(notes_of(it)))

it = by_title('둘과 넷 비교')
m0 = sorted(it['measures'][0], key=lambda c: c['t'])
m1 = sorted(it['measures'][1], key=lambda c: c['t'])
check('12과 1-1 첫마디 8분', len(m0) == 8 and all(abs(c['d'] - 0.5) < 0.01 for c in m0), '%d칸' % len(m0))
check('12과 1-1 둘째마디 16분', len(m1) == 16 and all(abs(c['d'] - 0.25) < 0.01 for c in m1), '%d칸' % len(m1))

it = by_title('한 박에 셋')
m1 = sorted(it['measures'][1], key=lambda c: c['t'])
check('13과 1단계 셋잇단', len(m1) == 12 and all(abs(c['d'] - 1 / 3) < 0.02 for c in m1), '%d칸' % len(m1))

it = by_title('작은 별')
first = sorted(it['measures'][0], key=lambda c: c['t'])
check('1과 작은 별', [(c['s']) for c in first] == [-2, -2, 2, 2],
      str([c['s'] for c in first]) + ' (도 도 솔 솔 = -2 -2 2 2)')

it = by_title('비행기')
first = sorted(it['measures'][0], key=lambda c: c['t'])
check('2과 비행기', [c['s'] for c in first] == [0, -1, -2, -1],
      str([c['s'] for c in first]) + ' (미 레 도 레 = 0 -1 -2 -1)')

it = by_title('빙고 종합')
check('21과 빙고 종합', len(it['measures']) == 8, '%d마디' % len(it['measures']))

# ── 4. 모든 곡이 8마디이고 멜로디(음높이)인지
bad_songs = [s2['title'] for s2 in songs if len(s2['measures']) != 8]
check('응용곡 8마디', not bad_songs, str(bad_songs[:4]))
bad_pitch = [s2['title'] for s2 in songs
             if not any(c['s'] is not None and c['s'] != 2 for m in s2['measures'] for c in m)]
check('응용곡 멜로디', not bad_pitch, '음높이가 한 가지인 곡 %s' % bad_pitch[:3])

# ── 5. 리듬 연습은 솔(G4) 한 음
bad_rhythm = []
for it in exs:
    if it['type'] != 'rhythm':
        continue
    steps = {c['s'] for m in it['measures'] for c in m if c['s'] is not None}
    if steps - {2}:
        bad_rhythm.append((it['title'], sorted(steps)))
check('리듬 연습은 솔 한 음', not bad_rhythm, str(bad_rhythm[:3]))

print('\n'.join(notes))
print('\n%d checks, %d failures' % (len(notes), len(fails)))
sys.exit(1 if fails else 0)
