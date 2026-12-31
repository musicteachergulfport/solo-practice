#!/usr/bin/env python3
"""The pieces inside every set, suite and sonata, from IMSLP's page notes.     usage: python3 -I parts.py cache.jsonl     writes catalog/setlist.json
{IMSLP title: {h: "34 waltzes", w: "Waltz", n: 34, p: [names, where known], mv: 1 for movements, a: [other names], c: ["D.779", "Op.50"]}}"""
import html, json, re, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent.parent
def field(x, k): m = re.search(r'\n\|' + re.escape(k) + r'[ ]*=(.*?)(?=\n[ ]*\|)', x, re.S); return m[1].strip() if m else ''
def keyname(k):
    k = k.strip(); m = re.fullmatch(r'([A-Ga-g])(b|#|♭|♯|-flat|-sharp)?m?', k)
    return f"{m[1].upper()}{ {'b': '-flat', '#': '-sharp', '♭': '-flat', '♯': '-sharp'}.get(m[2], m[2] or '')} {'major' if m[1].isupper() else 'minor'}" if m else ''
def clean(t):
    t = html.unescape(re.sub(r'<ref.*?</ref>|<ref[^>]*/>', '', t, flags=re.S)); t = re.sub(r"<br ?/?>", ' ', t); t = re.sub(r"<[^>]+>|'{2,}", '', t)
    t = re.sub(r'\{\{(?:K|Key)\|([^{}|]*)\}\}', lambda m: keyname(m[1]), t, flags=re.I)
    t = re.sub(r'\{\{LinkWork\|([^{}|]*)\|([^{}|]*)[^{}]*\}\}', r'\1, \2', t); t = re.sub(r'\{\{(?:RISMc?|tooltip|abbr|lang)\|[^{}|]*\|([^{}|]*)\}\}', r'\1', t, flags=re.I)
    for _ in range(3): t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t); t = re.sub(r'\[https?:\S+ ?([^\]]*)\]', r'\1', t); t = re.sub(r'[♩♪𝅗𝅥.]*\s*=\s*\d+', '', t) if '=' in t else t
    t = re.sub(r'\(?\b\d+ (?:bars|measures)\)?', '', t); t = re.sub(r'\(([^()]*?)[\s,;.]*\)', lambda m: f'({m[1].strip()})' if re.search(r'\w', m[1]) else '', t)
    return re.sub(r'\s+([,.;)])', r'\1', re.sub(r'\s{2,}', ' ', t)).strip(' ,;:-–') 
def shut(t): return t + ')' * max(0, t.count('(') - t.count(')'))
def items(x, want=None):
    sub = re.findall(r'\{\{#subitem:([^{}]*(?:\{\{[^{}]*\}\}[^{}]*)*)\}\}', x)
    if sub:
        o, deep = [], []
        for s in sub:
            d = {}
            for y in re.split(r'\|(?=\w+=)', s): k, _, v = y.partition('='); d[k.strip()] = v
            (o if d.get('level', '1').strip() == '1' else deep).append(clean(d.get('title', '')) + (f" in {keyname(d['key'])}" if keyname(d.get('key', '')) and ' in ' not in d.get('title', '') else ''))
        return deep if want and len(deep) == want else o
    l = [y.strip() for y in x.split('\n')]; top = [y for y in l if re.match(r'#(?![#:*;])', y)]
    deep = [y for y in l if re.match(r'(##|:#|\*#)(?![#:*;])', y)]
    if want and len(deep) == want: return [clean(y[2:]) for y in deep]
    if len(top) > 1: return [clean(y[1:]) for y in top]
    o = [];
    for y in l:
        m = re.match(r'[:*]{1,2}\s*(?:No\.? ?|N[°º] ?)?(\d+)[.):]\s*(.+)', y)
        if m and int(m[1]) == len(o) + 1: o.append(clean(m[2]))
    return o if len(o) > 1 else []
ONE = {'pieces': 'Piece', 'waltzes': 'Waltz', 'studies': 'Study', 'fugues': 'Fugue', 'fugues.': 'Fugue', 'etudes': 'Etude', 'études': 'Étude', 'dances': 'Dance', 'ländler': 'Ländler', 'écossaises': 'Écossaise', 'sketches': 'Sketch', 'marches': 'March', 'bagatelles': 'Bagatelle'}
def word(h):
    m = re.match(r'(\d+)\s+(?:or more\s+)?(.*)', h)
    if not m: return None, ''
    t = [w for w in re.split(r'[\s(,:;]+', m[2]) if w]; w = next((w for w in reversed(t[:3]) if re.fullmatch(r"[^\W\d]+", w) and (w.lower() in ONE or w.lower().endswith('s'))), '').lower()
    return int(m[1]), ONE.get(w) or (w[:-1].capitalize() if len(w) > 4 and w.endswith('s') else '')
out, stat = {}, [0, 0]
for l in open(sys.argv[1]):
    d = json.loads(l); x = d['i']; mv = field(x, 'Number of Movements/Sections'); head = clean(mv.split('\n')[0].split('{{#')[0].lstrip('#:')) if not mv.startswith(('#', ':1')) else ''
    n, w = word(head); p = [shut(q) for q in items(mv, n)]; e = {}
    if len(p) > 200: p = []
    if n is None: n = len(p)
    if len(p) > 1 and n and len(p) != n and not p[len(p) - 1]: p = []
    if len(p) > 1: n = max(len(p), 0); stat[0] += 1
    elif 1 < (n or 0) <= 200 and w and w not in ('Variation', 'Section', 'Volume', 'Book', 'Part', 'Theme', 'Measure', 'Bar', 'Page', 'Set', 'Movement'): stat[1] += 1
    else: n = 0
    ismv = bool(re.search(r'movement|section', head, re.I)) or (not w and re.search(r'sonata|sonatina|suite|partita|concert', d['t'], re.I) and not re.match(r'\d+ ', d['t']))
    if n > 1:
        e = dict(h=(head if w and len(head) < 40 and head.startswith(str(n)) else f"{n} {'movements' if ismv else 'pieces'}").rstrip(':. '), w=w or ('Movement' if ismv else 'No.'), n=n)
        if len(p) > 1 and any(p): e['p'] = [q[:110] for q in p]
        if ismv or w in ('Movement', 'Section'): e['mv'] = 1
    a = [clean(q) for q in re.split(r'\s*;\s*|<br ?/?>|\n', field(x, 'Alternative Title'))]; a = [q.lstrip(':*# ') for q in a if 3 < len(q) < 70 and q not in d['t']][:6]
    c = [clean(q) for q in re.split(r'\s*;\s*|<br ?/?>|\n', field(x, 'Opus/Catalogue Number'))]; c = [q for q in c if re.search(r'\d', q) and len(q) < 26 and q.replace(' ', '') not in d['t'].replace(' ', '')][:4]
    if a: e['a'] = a
    if c: e['c'] = c
    if e: out[d['t']] = e
(root / 'catalog/setlist.json').write_text(json.dumps(dict(sorted(out.items())), ensure_ascii=False, separators=(',', ':')) + '\n')
print(stat, 'named, counted;', len(out), 'pages;', (root / 'catalog/setlist.json').stat().st_size // 1024, 'KB')
