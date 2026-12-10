import json, re, io, sys
src = open('/workspace/work/beat-practice-web/data.js', encoding='utf-8').read()
src = src[src.index('{'):]
if src.rstrip().endswith(';'):
    src = src.rstrip()[:-1]
data = json.loads(src)
for ln in data['lessons']:
    for st in ln.get('stages', []):
        for it in st.get('items', []):
            r = s = 0
            for m in it.get('measures', []):
                for c in m:
                    d = round(c['d'] * 12) / 12
                    if abs(d - 1.5) < 0.02 or abs(d - 3) < 0.02:
                        if it.get('type') == 'staff':
                            s += 1
                        else:
                            r += 1
            if r or s:
                print(ln['no'], st['label'], it.get('no'), it.get('title'), it.get('type'), 'rhythm=%d staff=%d' % (r, s))
