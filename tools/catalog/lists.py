#!/usr/bin/env python3
"""Fetch the lists the catalogue is made from (titles only, no scores), politely: one request at a time.

usage: lists.py <folder for raw lists>      then writes catalog/lists.json.gz, which is kept in the repository
IMSLP: page titles of the keyboard categories, through api.php, which its robots.txt allows (Crawl-delay 2).
Internet Archive: names of the items in its IMSLP collection, through its public scraping API.
"""
import gzip, json, sys, time, urllib.parse, urllib.request
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
def get(url, wait):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'solo-practice-catalogue/0.1'}), timeout=40) as r: d = json.load(r); time.sleep(wait); return d
        except Exception as e: print('retry', e, flush=True); time.sleep(5 * (i + 1))
    raise SystemExit('gave up: ' + url)
def imslp(cat):
    f = out / f'imslp-{cat.replace(" ", "-")}.json'
    if f.exists(): return
    t, c = [], {}
    while True:
        d = get('https://imslp.org/api.php?' + urllib.parse.urlencode(dict(action='query', list='categorymembers', cmtitle='Category:' + cat, cmlimit=500, cmnamespace=0, format='json', **c)), 2)
        t += [x['title'] for x in d['query']['categorymembers']]
        c = d.get('continue') or d.get('query-continue', {}).get('categorymembers')
        if not c: break
    f.write_text(json.dumps(t, ensure_ascii=False)); print(cat, len(t), flush=True)
def archive():
    f = out / 'archive-imslp.json'
    if f.exists(): return
    a, cur = [], None
    while True:
        d = get('https://archive.org/services/search/v1/scrape?' + urllib.parse.urlencode(dict(q='collection:imslp', fields='identifier,title,creator,imagecount', count=5000, **({'cursor': cur} if cur else {}))), 1)
        a += d['items']; cur = d.get('cursor')
        if not cur: break
    f.write_text(json.dumps(a, ensure_ascii=False)); print('archive', len(a), flush=True)
archive()
for c in ['For piano', 'For harpsichord', 'For keyboard', 'For clavichord']: imslp(c)
L = dict(imslp=sorted({t for c in ('piano', 'harpsichord', 'keyboard', 'clavichord') for t in json.loads((out / f'imslp-For-{c}.json').read_text())}),
         archive=[[x['identifier'], *(v[0] if isinstance(v := x.get(k) or '', list) else v for k in ('title', 'creator'))] for x in json.loads((out / 'archive-imslp.json').read_text())])
f = Path(__file__).resolve().parent.parent.parent / 'catalog/lists.json.gz'; f.write_bytes(gzip.compress(json.dumps(L, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)); print(f, f.stat().st_size // 1000, 'KB')
