"""Which piece is this? Turns the title of a score into a composer and a key (bwva114, op27/2, k545 ...), so that all versions of a piece meet."""
import re, unicodedata
from pathlib import Path
here = Path(__file__).resolve().parent
def fold(s): return ''.join(c for c in unicodedata.normalize('NFKD', s or '') if not unicodedata.combining(c)).lower().replace('ł', 'l').replace('ß', 'ss')
def table(f, n):
    for l in (here / f).read_text().splitlines():
        if l.strip() and l[0] != '#':
            a = [x.strip() for x in re.split(r' \|(?: |$)', l)]
            yield a + [''] * (n - len(a))
COMPOSERS = {}
for name, rx, years, land, period, wiki, limit in table('composers.txt', 7):
    COMPOSERS[name] = dict(name=name, rx=re.compile(rf'(?<![a-z])(?:{rx.strip()})(?![a-z])'), years=years, land=land, period=period, wiki=wiki, limit=limit)
FAMOUS = []
def by_last(last):
    k = [n for n in COMPOSERS if fold(n).split(' (')[0].endswith(fold(last)) or fold(last) in fold(n).split()]
    pick = dict(bach='Johann Sebastian Bach', mozart='Wolfgang Amadeus Mozart', schumann='Robert Schumann', mendelssohn='Felix Mendelssohn', strauss='Johann Strauss II').get(fold(last))
    return pick or k[0]
for c, key, title, rx in table('famous.txt', 4): FAMOUS.append(dict(composer=by_last(c), key=key, title=title, rx=re.compile(rx) if rx else None, rank=len(FAMOUS)))
KEYED = {(f['composer'], f['key']): f for f in FAMOUS}

def composer(who, title):
    who, title = fold(who), fold(title)
    for text in (who, title):
        hit = [c for c in COMPOSERS.values() if c['rx'].search(text)]
        if hit: return max(hit, key=lambda c: len(c['rx'].search(text)[0]))['name']
CAT = {'Johann Sebastian Bach': 'bwv', 'Christian Petzold': 'bwv', 'Carl Philipp Emanuel Bach': 'wq', 'Wolfgang Amadeus Mozart': 'k', 'Leopold Mozart': 'k', 'Joseph Haydn': 'hob', 'Franz Schubert': 'd', 'George Frideric Handel': 'hwv', 'Domenico Scarlatti': 'k', 'Franz Liszt': 's', 'Claude Debussy': 'l', 'Henry Purcell': 'z'}
ROMAN = dict(i=1, ii=2, iii=3, iv=4, v=5, vi=6, vii=7, viii=8, ix=9, x=10, xi=11, xii=12, xiii=13, xiv=14, xv=15, xvi=16)
NO = r'(?:[ ,./:;-]*(?:no?s?|nr|num|numero|n°|n[ro]o?|number|#|№)?[ .:°#-]*)'
def key(name, text):
    """catalogue number of the piece, or None"""
    t = fold(text).replace('_', ' ')
    c = CAT.get(name)
    if c == 'bwv':
        m = re.search(r'(?:sinfonia|(?:3|three)[ -]*part invention)s?[ ]*(?:n[or]?)?[ .]*(\d+)(?![ -]*part)', t)
        if m and 'bwv' not in t and int(m[1]) < 16: return f'bwv{786 + int(m[1])}'
        m = re.search(r'(?:bwv|bmv)?[ .]*(?:anh|ahn|anhang)[ .a-z]*?(\d{2,3})', t)
        if m: return f'bwva{int(m[1])}'
        m = re.search(r'(?:bwv|bmv)[ .:-]*(\d+)([a-e]?)(?![a-z])', t)
        if m: return f'bwv{int(m[1])}{m[2]}'
    elif c == 'k':
        m = re.search(r'(?<![a-z])(?:kv|k|kochel)[ .:]*(\d+)', t)
        if m and int(m[1]) in (1, 15) and name.endswith('Mozart'):   # the childhood notebooks: every piece has a letter
            x = re.search(r'(?:kv|k|kochel)[ .:]*(?:1|15) ?([a-z]{1,2})(?![a-z])', t); return f'k{int(m[1])}' + (x[1] if x else '')
        if m: return f'k{int(m[1])}'
    elif c == 'hob':
        m = re.search(r'hob[a-z]*[ .:]*([ivx]+|\d+)[ .:/-]+(?:no?[ .]*)?(\d+)', t)
        if m: return f'hob{ROMAN.get(m[1], m[1])}/{int(m[2])}'
    elif c in ('d', 's', 'l', 'hwv', 'wq', 'z'):
        m = re.search(rf'(?<![a-z\'])(?:{c}|{dict(d="deutsch", wq="h").get(c, c)})[ .:]*(\d+){"(?:" + NO + r"(\d+)(?![0-9]))?" if c in "ds" else ""}(?!\w)', t)
        if m: return f'{c}{int(m[1])}' + (f'/{int(m[2])}' if m.lastindex and m.lastindex > 1 and int(m[2]) < 60 else '')
    m = re.search(r'woo[ .:]*(\d+)' + rf'(?:{NO}(\d+)(?!\d))?', t)
    if m: return f'woo{int(m[1])}' + (f'/{int(m[2])}' if m[2] and int(m[2]) < 40 else '')
    m = re.search(rf'(?<![a-z])op(?:us|p)?[ .:]*(?:posth[a-z.]*[ ]*)?(\d+)[ab]?(?:{NO}(\d+|[ivx]+(?![a-z]))(?!\d))?', t)
    if m:
        o, n = int(m[1]), m[2]
        if n is None:                                                   # "Prelude No. 4, Op. 28"
            k = re.search(r'(?:no|nr|n°|#|№)[ .:]*(\d+)', t[:m.start()] + ' ' + t[m.end():]); n = k and k[1]
            if n and re.search(r'sonata\b|ballad|scherzo|polonaise|concerto|symphon|hungarian rhap|suite|quartet|trio', t): n = None   # that number counts the composer's works, not the pieces of the opus
        n = ROMAN.get(n, n) if n else None
        if name == 'Franz Schubert' and o in (90, 142): o, pre = {90: 899, 142: 935}[o], 'd'
        else: pre = 'op'
        return f'{pre}{o}' + (f'/{int(n)}' if n and int(n) < 60 else '')
def famous(name, title):
    t = fold(title)
    for f in FAMOUS:
        if f['rx'] and f['composer'] == name and f['rx'].search(t): return f['key']
SONATAS = {14: 'op27/2', 8: 'op13', 20: 'op49/2', 19: 'op49/1', 23: 'op57', 21: 'op53', 17: 'op31/2', 1: 'op2/1', 2: 'op2/2', 3: 'op2/3', 4: 'op7', 5: 'op10/1', 6: 'op10/2', 7: 'op10/3', 9: 'op14/1', 10: 'op14/2', 11: 'op22', 12: 'op26', 13: 'op27/1', 15: 'op28', 16: 'op31/1', 18: 'op31/3', 22: 'op54', 24: 'op78', 25: 'op79', 26: 'op81', 27: 'op90', 28: 'op101', 29: 'op106', 30: 'op109', 31: 'op110', 32: 'op111'}
def nice(k):
    """op27/2 -> Op. 27 No. 2"""
    m = re.fullmatch(r'([a-z]+)(\d+[a-z]{0,2})(?:/(\d+))?', k or '')
    if not m: return ''
    p, a, b = m.groups()
    if p == 'hob': return f'Hob. {next((r.upper() for r, v in ROMAN.items() if str(v) == a), a)}:{b}'
    lab = dict(bwv='BWV ', bwva='BWV Anh. ', op='Op. ', k='K. ', d='D. ', s='S. ', l='L. ', hwv='HWV ', woo='WoO ', wq='Wq. ', z='Z. ').get(p)
    return (lab + a + (f' No. {b}' if b else '')) if lab else ''
