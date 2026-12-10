import json
src = open('/workspace/work/beat-practice-web/data.js', encoding='utf-8').read()
src = src[src.index('{'):]
if src.rstrip().endswith(';'):
    src = src.rstrip()[:-1]
data = json.loads(src)
from collections import Counter
cnt = Counter()
where = {}
for ln in data['lessons']:
    for st in ln.get('stages', []):
        for it in st.get('items', []):
            for m in it.get('measures', []):
                for c in m:
                    d = round(c['d'] * 12) / 12
                    if c.get('s') is None:
                        cnt[d] += 1
                        where.setdefault(d, []).append((ln['no'], it.get('title'), it.get('type')))
for d in sorted(cnt):
    print('rest d=%s  count=%d  e.g. %s' % (d, cnt[d], where[d][:3]))
