#!/usr/bin/env python3
"""What do we have for a piece?      usage: python3 -I lookup.py "minuet d minor bach anh 132" """
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(here))
import works as W
q = [w for w in ''.join(c if c.isalnum() else ' ' for c in W.fold(' '.join(sys.argv[1:]))).split() if w not in ('in', 'the', 'of', 'by', 'and', 'no', 'op')]
def score(t): t = f" {''.join(c if c.isalnum() else ' ' for c in W.fold(t))} "; return sum(f' {w} ' in t or len(w) > 4 and w in t for w in q)
F = json.loads((root / 'catalog/find.json').read_text()); T = json.loads((root / 'catalog/titles.json').read_text())
hits = [(score(w['t'] + ' ' + w.get('alt', '') + ' ' + F['composers'][w['c']]['n']), len(w.get('v', [])), w) for w in F['works']]
for s, n, w in sorted(hits, key=lambda x: (-x[0], -x[1]))[:5]:
    print(f"\n#{w['id']}  {w['t']}  ({F['composers'][w['c']]['n']})")
    for v in w.get('v', []): print('   ready:', v['id'], '|', v['l'], '|', v['s'], v.get('e', ''))
    for x in w.get('s', []): print('   scan: https://imslp.org/wiki/' + x[0].replace(' ', '_'), '| https://archive.org/details/' + x[1] if len(x) > 1 else '| no copy in the Internet Archive')
print('\nother titles:')
for s, t, who, a in sorted(((score(x[0] + ' ' + who), x[0], who, x[1:]) for who, l in T.items() for x in l), key=lambda x: -x[0])[:6]: print('  ', f'{t} ({who})', *('https://archive.org/details/' + i for i in a))
