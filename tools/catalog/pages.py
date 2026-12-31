#!/usr/bin/env python3
"""IMSLP page notes (parts, other names, numbers, instruments) for the pages of our composers.   usage: python3 -I pages.py cache.jsonl
Fifty titles a call, two seconds apart, text only; runs on from where it stopped."""
import gzip, json, re, sys, time, html, urllib.parse, urllib.request
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(here))
F = json.loads((root / 'catalog/find.json').read_text()); T = json.loads((root / 'catalog/titles.json').read_text())
fam = {c['n'].split(' (')[0].replace(' II', '').split()[-1] for c in F['composers']}
want = {s[0] for w in F['works'] for s in w.get('s', [])} | {f'{x[0]} ({who})' for who, l in T.items() if who.split(',')[0] in fam for x in l}
out = Path(sys.argv[1]); have = {json.loads(l)['t'] for l in out.open()} if out.exists() else set()
todo = sorted(want - have); print(len(want), 'pages,', len(todo), 'to ask for', flush=True)
def ask(l, n=0):
    b = urllib.parse.urlencode(dict(action='query', prop='revisions', rvprop='content', format='json', redirects=1, titles='|'.join(l))).encode()
    try: return json.load(urllib.request.urlopen(urllib.request.Request('https://imslp.org/api.php', b, {'User-Agent': 'solo-practice-catalogue/0.1'}), timeout=90))['query']
    except Exception as e:
        if n > 3: raise
        print('waiting:', str(e)[:80], flush=True); time.sleep(20 * (n + 1)); return ask(l, n + 1)
with out.open('a') as f:
    for i in range(0, len(todo), 50):
        l = todo[i:i + 50]; q = ask(l); to = {x['from']: x['to'] for k in ('normalized', 'redirects') for x in q.get(k, [])}; pg = {p['title']: p for p in q.get('pages', {}).values()}
        for t in l:
            r = to.get(t, t); r = to.get(r, r); x = pg.get(r, {}).get('revisions', [{}])[0].get('*', ''); j = x.find('*****WORK INFO*****')
            f.write(json.dumps({'t': t, 'r': r, 'i': x[j:j + 14000] if j >= 0 else '', 'four': len(re.findall(r'(?i)piano,? 4[- ]?hands', x[:j]))}, ensure_ascii=False) + '\n')
        f.flush(); time.sleep(2)
        if i % 1000 == 0: print(i, flush=True)
print('done')
