#!/usr/bin/env python3
"""Look up the history ahead of time: catalog/about.json with the opening of each Wikipedia article for composers and pieces.

usage: python3 -I about.py            (asks only for articles that are not there yet; waits as long as Wikipedia asks)
Texts are Wikipedia's, CC BY-SA 4.0; the page shows the link next to each.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(here))
import works as W
f = root / 'catalog/about.json'; f.parent.mkdir(exist_ok=True); A = json.loads(f.read_text()) if f.exists() else {}
def api(**q):
    u = 'https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', formatversion=2, maxlag=5, **q))
    for i in range(12):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'solo-practice-catalogue/0.1 (educational; one request at a time)'}), timeout=40) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(60, int(e.headers.get('retry-after') or 10) + 2))
    sys.exit('Wikipedia is busy; run this again later')
def trim(t, n=900):
    t = re.sub(r'\s*\(\s*(?:[;,]\s*)*\)', '', re.sub(r'\s+', ' ', t)).strip()
    if len(t) <= n: return t
    k = max(t.rfind(m, 0, n) for m in ('. ', '." ')); return t[:k + 1] if k > 200 else t[:n] + '…'
want = {c['wiki'] for c in W.COMPOSERS.values()} | {w for _, _, w in W.table('wiki.txt', 3)}
todo = sorted(want - set(A)); print(len(want), 'articles,', len(todo), 'to ask for')
for i in range(0, len(todo), 20):
    b = todo[i:i + 20]; d = api(prop='extracts|pageimages|info', inprop='url', exintro=1, explaintext=1, exlimit=20, piprop='thumbnail', pithumbsize=330, pilicense='free', pilimit=20, redirects=1, titles='|'.join(b))['query']
    to = {x['from']: x['to'] for x in d.get('normalized', []) + d.get('redirects', [])}; P = {p['title']: p for p in d['pages']}
    for t in b:
        k = t
        for _ in range(3): k = to.get(k, k)
        p = P.get(k)
        A[t] = None if not p or p.get('missing') or not p.get('extract') else dict(t=p['title'], u=p['canonicalurl'], x=trim(p['extract']), **({'img': p['thumbnail']['source']} if 'thumbnail' in p else {}))
    f.write_text(json.dumps(A, ensure_ascii=False, indent=0) + '\n'); print(i + len(b), flush=True)
# the composers with many titles in the big list, so that their story does not depend on a connection
T = json.loads((root / 'catalog/titles.json').read_text()); F = json.loads((root / 'catalog/find.json').read_text()); KNOWN = {W.fold(c['n']): c['w'] for c in F['composers']}
who = [w for w in sorted(T, key=lambda w: -len(T[w])) if len(T[w]) >= 14 and ', ' in w][:640]; flip = lambda w: ' '.join(w.split(', ')[1:] + w.split(', ')[:1])
for w in who:
    c = W.composer(flip(w), '')
    if c and W.fold(flip(w)).split()[-1] in W.fold(c) and len(W.fold(flip(w)).split()[0]) > 2 and W.fold(flip(w)).split()[0][:3] == W.fold(c).split()[0][:3]: A['@' + w] = W.COMPOSERS[c]['wiki']
todo = [w for w in who if '@' + w not in A]; print(len(todo), 'composers to ask for', flush=True)
for i in range(0, len(todo), 20):
    b = todo[i:i + 20]; d = api(prop='extracts|pageimages|info', inprop='url', exintro=1, explaintext=1, exlimit=20, piprop='thumbnail', pithumbsize=330, pilicense='free', pilimit=20, redirects=1, titles='|'.join(map(flip, b)))['query']
    to = {x['from']: x['to'] for x in d.get('normalized', []) + d.get('redirects', [])}; P = {p['title']: p for p in d['pages']}
    for w in b:
        k = flip(w)
        for _ in range(3): k = to.get(k, k)
        p = P.get(k); x = trim(p['extract'], 600) if p and p.get('extract') else ''
        A['@' + w] = dict(t=p['title'], u=p['canonicalurl'], x=x, **({'img': p['thumbnail']['source']} if 'thumbnail' in p else {})) if re.search(r'compos|pianist|organist|musician|harpsichord', x[:400], re.I) else None
    f.write_text(json.dumps(A, ensure_ascii=False, indent=0) + '\n'); print(i + len(b), flush=True)
f.write_text(json.dumps(A, ensure_ascii=False, indent=0) + '\n')
print('no article:', [t for t in sorted(want) if not A.get(t)])
