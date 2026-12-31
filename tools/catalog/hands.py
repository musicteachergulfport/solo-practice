#!/usr/bin/env python3
"""Which copies in the Internet Archive are not for solo piano?  Looks at the names of the PDF files in each item (arrangements say so there).
Only for the pieces in find.json; the page looks at every other copy itself, when it shows one (hunt.four).
usage: python3 -I hands.py cache.jsonl      writes catalog/notsolo.txt, one item a line"""
import json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parent.parent.parent
F = json.loads((root / 'catalog/find.json').read_text())
items = {s[1] for w in F['works'] for s in w.get('s', []) if len(s) > 1}
C = Path(sys.argv[1]); have = {(d := json.loads(l))['i']: d['f'] for l in C.open()} if C.exists() else {}
def look(i):
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://archive.org/metadata/{i}/files', headers={'User-Agent': 'solo-practice-catalogue/0.1'}), timeout=40)); return i, [f['name'] for f in d.get('result', []) if f['name'].lower().endswith('.pdf') and not f['name'].lower().endswith('_text.pdf')]
    except Exception: return i, None
todo = sorted(items - set(have)); print(len(items), 'items,', len(todo), 'to look at', flush=True)
with C.open('a') as o, ThreadPoolExecutor(12) as ex:
    for k, (i, f) in enumerate(ex.map(look, todo)):
        if f is not None: have[i] = f; o.write(json.dumps(dict(i=i, f=f), ensure_ascii=False) + '\n')
        if k % 500 == 0: o.flush(); print(k, flush=True)
RX = re.compile(r'(?i)4[ _-]?(hand|mains|h[aä]nd|ms\b)|four[ _-]?hand|vierh|zu[ _]?4|4h[_.]|duet|violin|cello|flute|orch|2[ _-]?(pianos|pf)|organ(?!o)|quartet|trio[_.]|guitar|voice|vocal')
bad = sorted(i for i, f in have.items() if i in items and f and all(RX.search(n) for n in f)); (root / 'catalog/notsolo.txt').write_text('\n'.join(bad) + '\n'); print(len(bad), 'not solo;', sum(i not in have for i in items), 'could not be looked at')
