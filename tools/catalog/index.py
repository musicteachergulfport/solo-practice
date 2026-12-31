#!/usr/bin/env python3
"""Join everything into the two lists the search page reads.

usage: python3 -I index.py      reads scores/, scores/library/ and catalog/, writes catalog/find.json and catalog/titles.json
find.json:   the pieces with playable scores and the famous pieces, each with its versions, scans and articles
titles.json: every other title in IMSLP's keyboard categories, by composer, with the Internet Archive's copy where there is one
"""
import collections, gzip, html, json, re, sys
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(here))
import works as W
cat = root / 'catalog'; cat.mkdir(exist_ok=True)
A = json.loads((cat / 'about.json').read_text()) if (cat / 'about.json').exists() else {}
V = json.loads((cat / 'videos.json').read_text()) if (cat / 'videos.json').exists() else {}
LIB = json.loads((root / 'scores/library/library.json').read_text())
FIX = {i: (c, k, t) for i, c, k, t, _ in W.table('fix.txt', 5)}
for d in LIB:
    if d['id'] in FIX: d['composer'], d['key'], d['title'] = FIX[d['id']]
NOTSOLO = set((cat / 'notsolo.txt').read_text().split()) if (cat / 'notsolo.txt').exists() else set()
OWN = [json.loads(f.read_text()) for f in sorted((root / 'scores').glob('*/card.json'))]
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', W.fold(s)).strip()
slug = lambda c, k: re.sub(r'[^a-z0-9]+', '-', f"{'strauss' if c.startswith('Johann Strauss') else W.fold(c).split(' (')[0].split()[-1]}-{k.removeprefix('t:')}").strip('-')

# IMSLP pages and the Archive's copies
pages = {}
LISTS = json.loads(gzip.decompress((cat / 'lists.json.gz').read_bytes()))
for t in LISTS['imslp']:
    t = html.unescape(t); m = re.fullmatch(r'(.*?) \(([^()]*(?:\([^()]*\))?[^()]*)\)', t)
    if m: pages[t] = (m[1], m[2])
arch = {}
for i, t, c in LISTS['archive']: i in NOTSOLO or arch.setdefault((norm(html.unescape(t)), norm(html.unescape(c))), i)
def name(who): p = who.split(', '); return ' '.join(p[1:] + p[:1])
exact, coll, words = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
known = {}
def mine(who):
    if who not in known:
        n = name(who); c = W.composer(n, ''); f = W.fold(n)
        known[who] = c if c and W.fold(c).split(' (')[0].replace(' ii', '').split()[-1] in f and (c not in ('Johann Sebastian Bach', 'Wolfgang Amadeus Mozart', 'Johann Strauss II', 'Robert Schumann', 'Domenico Scarlatti') or norm(c.replace(' II', ''))[:9] in norm(n)) else None
    return known[who]
for full, (t, who) in pages.items():
    c = mine(who)
    if not c: continue
    k = W.key(c, t); m = re.search(r'BWV (\d+)-(\d+)', t)
    if m:
        for n in range(int(m[1]), int(m[2]) + 1): coll[c, f'bwv{n}'].append(full)
    elif k: exact[c, k].append(full); coll[c, k.split('/')[0]].append(full) if '/' not in k else None
    words[c].append((W.fold(t), full))
other = {(W.by_last(a), k): p for a, k, p in W.table('imslp.txt', 3)}
NOTES = {i: (n, x) for i, n, x in W.table('notes.txt', 3)}
def scans(c, k, rx):
    hit = [o for o in (other.get((c, k)) or other.get((c, k.split('/')[0])),) if o] + exact.get((c, k), [])
    if '/' in k: hit += coll.get((c, k.split('/')[0]), [])
    elif k[0] in 'bk' : hit += coll.get((c, k), [])
    if not hit and rx: hit = [f for t, f in words[c] if rx.search(t)][:4]
    return list(dict.fromkeys(hit))[:4]
def scan(full):
    m = re.fullmatch(r'(.*?) \(([^()]*(?:\([^()]*\))?[^()]*)\)', full); a = arch.get((norm(m[1]), norm(m[2]))); return [full, a] if a else [full]

wiki = collections.defaultdict(dict)
for last, k, art in W.table('wiki.txt', 3):
    m = re.fullmatch(r'bwv(\d+)-(\d+)', k)
    for q in ([f'bwv{n}' for n in range(int(m[1]), int(m[2]) + 1)] if m else [k]): wiki[W.by_last(last)].setdefault(('~' if m else '') + q, art)
def articles(c, k):
    w = wiki[c]; piece = w.get(k); up = w.get('~' + k) or (w.get(k.split('/')[0]) if '/' in k else None)
    if c in ('Johann Sebastian Bach', 'Christian Petzold') and re.fullmatch(r'bwva1[123]\d', k): up = 'Notebook for Anna Magdalena Bach'
    return [a if a and A.get(a) else None for a in (piece, up if up != piece else None)]

def tidy(t, c):
    """a readable label out of an uploader's title"""
    if sum(ord(x) > 0x17f for x in t) + len(re.findall(r'[ÃÐÑØÙ¿½]', t)) > 2: return ''
    last = re.escape(c.split(' (')[0].split()[-1]); first = '|'.join(re.escape(x) for x in c.split(' (')[0].split()[:-1]); t = re.sub(r'[_\s]+', ' ', t).replace('\\', '')
    t = re.sub(rf'(?i)\s*[-–—:,(|]*\s*(?:by\s+)?(?:(?:{first}|[A-Z]\.?)[ .]*){{0,4}}{last}(?:\'s)?\s*(?:\(?\d{{4}}\s*-\s*\d{{4}}\)?)?[)]?\s*[-–—:,|]*\s*', ' ', t)
    t = re.sub(r'(?i)\(?\b(piano solo|solo piano|sheet music|for piano|full version|original)\b\)?', '', t); t = re.sub(r'\(\s*\)|^[\s\-–:,.]+|[\s\-–:,(]+$', '', re.sub(r'\s{2,}', ' ', t)).strip()
    return t[:1].upper() + t[1:] if len(t) > 2 else ''
g = collections.defaultdict(list)
for d in LIB: g[d['composer'], d['key']].append(d)
for d in OWN: g[d['composer'], d['key']].insert(0, d)
for f in W.FAMOUS: g[f['composer'], f['key']]
comps = sorted({c for c, _ in g} | set(W.COMPOSERS)); works, used = [], set()
SRC = {'kern': 'KernScores', 'trainer': 'MuseTrainer library', 'pdmx': 'MuseScore community', 'own': 'Solo Practice'}
for (c, k), v in g.items():
    f = W.KEYED.get((c, k)); s = scans(c, k, f and f['rx']); used |= {x for x in s if x in exact.get((c, k), [])}
    e = exact.get((c, k), []); t = f['title'] if f else None
    if not t and e: t = re.sub(r'\b(Op|K|Hob|BWV|HWV|No|Anh|D|S)\.(?=[\dXV])', r'\1. ', pages[e[0]][0]).replace('/300i', '')
    if not t: t = (v[0]['title'] if v[0]['src'] == 'kern' else tidy(v[0]['title'], c) or v[0]['title']); n = W.nice(k); t += f', {n}' if n and re.sub(r'[\W_]|n[or](?=\W*\d)', '', n.lower()) not in re.sub(r'[\W_]|n[or](?=\W*\d)|kv(?=\W*\d)', lambda m: 'k' if m[0] == 'kv' else '', t.lower()) else ''
    vs = []
    for d in sorted(v, key=lambda d: (d['src'] != 'own', d['src'] != 'kern', d.get('mv') or 0, d.get('part', ''))):
        l = d.get('label') or (f"{d['mv']}. {d.get('mark') or 'movement ' + str(d['mv'])}" if d['src'] == 'kern' and d.get('mv') else d.get('mark') or t if d['src'] == 'kern' else tidy(d['title'], c) or t)
        if d.get('part'): l += f" (part {ord(d['part']) - 96})"
        vs.append({x: y for x, y in dict(id=d['id'], l=l, s=SRC[d['src']], e=d.get('edition'), lic=d['licence'], u=d.get('url') or ('https://zenodo.org/records/15571083' if d['src'] == 'pdmx' else None), b=d['bars'], m=d['meter'], k=d.get('sharps', 0), f=1 if d.get('fingered') else 0, easy=1 if d.get('easy') else 0, arr=1 if d.get('arr') else 0, ok=1 if d.get('checked') else 0).items() if y not in (None, 0, '')})
    p, up = articles(c, k); alt = ' '.join(w for w in re.findall(r'[a-z]{4,}', re.sub(r'\\b|\[.*?\]|\?|\bmajor\b|\bminor\b', ' ', f['rx'].pattern))) if f and f['rx'] else ''
    works.append({x: y for x, y in dict(id=slug(c, k), c=comps.index(c), t=t, alt=alt, r=f['rank'] + 1 if f else 0, v=vs, s=[scan(x) for x in s], w=p, g=up, who=NOTES.get(slug(c, k), ('',))[0], n=NOTES.get(slug(c, k), ('', ''))[1], y=V.get(slug(c, k))).items() if y or x == 'c'})
ids = collections.Counter(w['id'] for w in works); assert max(ids.values()) == 1, [i for i, n in ids.items() if n > 1]
rest = collections.defaultdict(list)
for full, (t, who) in pages.items():
    if full not in used: a = arch.get((norm(t), norm(who))); rest[who].append([t, a] if a else [t])
C = [dict(n=c, y=W.COMPOSERS[c]['years'], l=W.COMPOSERS[c]['land'], p=W.COMPOSERS[c]['period'], w=W.COMPOSERS[c]['wiki']) for c in comps]
dump = lambda f, x: (cat / f).write_text(json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n')
dump('find.json', dict(composers=C, works=works)); dump('titles.json', rest)
# the pieces inside each set: r = number -> our piece; of = our piece -> [set, number] (0: the page is the piece itself)
SETS = json.loads((cat / 'setlist.json').read_text()); have = {(c, k): slug(c, k) for c, k in g}; of = {}
for (c, k), l in exact.items():
    for full in l:
        e = SETS.get(full)
        if not e: continue
        if (c, k) in have: of.setdefault(have[c, k], [full, 0])
        if e.get('mv') or not e.get('n'): continue
        for i in range(1, e['n'] + 1):
            if '/' not in k and (c, f'{k}/{i}') in have: x = have[c, f'{k}/{i}']; e.setdefault('r', {})[i] = x; of[x] = [full, i] if of.get(x, [0, 1])[1] else of[x]
for full, e in SETS.items():
    m = re.search(r'BWV (\d+)-(\d+)', full)
    if m and int(m[2]) - int(m[1]) + 1 == e.get('n'):
        for i in range(e['n']):
            x = have.get(('Johann Sebastian Bach', f'bwv{int(m[1]) + i}'))
            if x: e.setdefault('r', {})[i + 1] = x; of.setdefault(x, [full, i + 1])
for e in SETS.values(): e['r'] = {i: x for i, x in e.get('r', {}).items() if next(w for w in works if w['id'] == x).get('v')} or None
dump('sets.json', dict(of=of, sets={k: {a: b for a, b in e.items() if b} for k, e in SETS.items()}))
print(sum(1 for e in SETS.values() if e.get('n')), 'sets,', sum(len(e['r'] or {}) for e in SETS.values()), 'of their pieces ready;', len(of), 'of our pieces know their set')
print(len(works), 'pieces,', sum(len(w.get('v', [])) for w in works), 'playable scores;', sum(1 for w in works if w.get('v')), 'pieces ready;', sum(map(len, rest.values())), 'more titles;', sum(len(x) > 1 for r in rest.values() for x in r), 'with pages in the Archive;', sum(1 for w in works if w.get('w') or w.get('g')), 'pieces with an article')
print('no scan found:', [w['t'] for w in works if w.get('r') and not w.get('s')])
