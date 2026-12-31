#!/usr/bin/env python3
"""The story of a piece: reads scores/<id>/about.txt, fetches the articles and checks the videos, writes about.json.      usage: python3 -I tools/about.py <id> ...
about.txt, one "name: value" a line:
  added: 2026-12-31            (when it came into the library)
  composer: Franz Schubert     (title of the English Wikipedia article; also  piece:  and  collection:  where there is one)
  note: ...                    (one or two sentences of your own, only what a source says)
  video: <YouTube id> | who plays       (people playing on camera, live where possible; up to three)
Texts are Wikipedia's, CC BY-SA 4.0; the page links each one."""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
root = Path(__file__).resolve().parent.parent; UA = {'User-Agent': 'solo-practice/0.1 (educational; one request at a time)'}
def get(u):
    for _ in range(8):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(60, int(e.headers.get('retry-after') or 10) + 2))
    sys.exit('busy; run this again later')
def trim(t, n=900):
    t = re.sub(r'\(\s*[;,]\s*', '(', re.sub(r'\s*\(\s*(?:[;,]\s*)*\)', '', re.sub(r'\s+', ' ', t))).strip()
    if len(t) <= n: return t
    k = max([m.start() for m in re.finditer(r'(?<!\bNo)(?<!\bOp)(?<!\bNos)(?<!\b[A-Z])\.["”]? ', t[:n])] or [0]); return t[:k + 1] if k > 200 else t[:n] + '…'
def article(t):
    d = get('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', formatversion=2, prop='extracts|pageimages|info', inprop='url', exintro=1, explaintext=1, piprop='thumbnail', pithumbsize=330, pilicense='free', redirects=1, titles=t)))
    p = d['query']['pages'][0]
    if p.get('missing') or not p.get('extract'): sys.exit(f'no Wikipedia article "{t}"')
    return dict(t=p['title'], u=p['canonicalurl'], x=trim(p['extract']), **({'img': p['thumbnail']['source']} if 'thumbnail' in p else {}))
for i in sys.argv[1:]:
    d = root / 'scores' / i; f = d / 'about.json'; old = json.loads(f.read_text()) if f.exists() else {}; o = {}
    for l in (d / 'about.txt').read_text().splitlines():
        if not l.strip() or l[0] == '#': continue
        k, v = (x.strip() for x in l.split(':', 1))
        if k in ('added', 'note'): o[k] = v
        elif k in ('piece', 'collection', 'composer'): o[k] = next((x for x in (old.get(k),) if x and x['t'] == v), None) or article(v)
        elif k == 'video': y, _, who = (x.strip() for x in v.partition('|')); o.setdefault('y', []).append(dict(i=y, n=who, t=get(f'https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={y}')['title']))
        else: sys.exit(f'{i}: unknown line "{k}"')
    f.write_text(json.dumps(o, ensure_ascii=False, indent=1) + '\n'); print(i, {k: v['t'] if isinstance(v, dict) else v for k, v in o.items()})
