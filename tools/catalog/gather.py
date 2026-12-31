#!/usr/bin/env python3
"""Choose the playable scores and copy them to scores/library/ with library.json (who, what, licence, link).

usage: python3 -I gather.py <PDMX folder with PDMX.csv and mxl.tar.gz> <folder with the kern and MuseTrainer clones> [composers, a regular expression]
Only needed to widen the catalogue; everything it chooses is kept in the repository. Every file is engraved here once: what the
importer refuses is dropped, the same notes are kept once, and each piece keeps its best MAX versions.
"""
import collections, csv, hashlib, json, os, re, shutil, sys, tarfile
from concurrent.futures import ThreadPoolExecutor
import subprocess
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parent.parent
sys.path[:0] = [str(here), str(root / 'tools')]
import works as W
MAX = 8
csv.field_size_limit(10 ** 9)
na = lambda s: '' if s in ('NA', None) else s.strip()
BAD = re.compile(r"happy birthday|remix|medley|wannabe|inspir|homage|hommage|\btest|exercise in|\btab\b|unfinished|incomplete|excerpt|excercise|assignment|homework|theory|analysis|\bjig\b|in progress|\bwip\b|draft|practice|consecutive|\bduet|4 hands|four hands|vier hande|quatre mains|two pianos|2 pianos|concerto|flute|violin|viola\b|cello|clarinet|trumpet|horn\b|sax|guitar|ukulele|choir|satb|ttbb|quartet|quintet|trio\b(?!.*(menuet|minuet|scherzo))|recorder|harpsichord sound.*fugue only|psalm|hymn|\bmash|jazz|rock|swing|metal|lo-?fi|yeehaw|weird|bass line|harmoniz|fragment|my version|style of|a la mode|after (schubert|bach|chopin|mozart)|collaboration|variation on|theme from|anthem|[0-9a-f]{32}|skinner|nazareth passed|jesus of|labeaga|\b0?9[. ]\d|only part|wrong|parody|troll|meme|corrupt|a twist|reversal|\bcoda\b|\bbut in |on the kanon|submission|jay chou|\bcover\b", re.I)
EASY = re.compile(r'easy|easier|beginner|simpl|facil|leicht|level ?[12]|for kids|primer|student', re.I)
ARR = re.compile(r'\barr|transcri|piano solo version|\bin [a-g](b|#| flat| sharp)? (major|minor) version', re.I)
MV = re.compile(r'(\d)(?:st|nd|rd|th|er|e|\.)? ?(?:mov|mvt|satz|mouv)|(?:mov|mvt|satz|mouvement|movement)[a-z]*[ .#:]*(\d|iii|ii|iv|i)\b|(first|second|third|fourth) mov', re.I)
def tidy(t):
    """a title as it should be read: repairs text saved in the wrong alphabet, drops remarks about the sound"""
    def mend(m):
        b = b''.join(c.encode('latin-1') if ord(c) < 256 else c.encode('cp1252', 'ignore') for c in m[0])
        try: return b.decode('utf-8')
        except ValueError: return m[0]
    odd = '[\u0080-\u00bf\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192\u02c6\u02dc\u2013-\u203a\u20ac\u2122]'
    t = re.sub(f'[\u00c2-\u00df]{odd}|[\u00e0-\u00ef]{odd}{odd}', mend, t); t = re.sub('\u266d', '-flat', re.sub('\u266f', '-sharp', t)); t = re.sub('[\u0080-\u009f]', '', t)
    t = re.sub(r'\s*\(A ?= ?415 ?hz\)|\s*[-(]?\s*ha[rsp]+[is]*chord sound\)?', '', t, flags=re.I)
    t = re.sub(r'\b([ABDEG])\u00e2(?= m(?:ajor|inor))', r'\1-flat', t, flags=re.I)   # a flat sign of which only the first part is left
    if re.search('[\u00d0\u00d1\u00d8\u00d9]', t): t = ' '.join(x for x in re.split(r' / | - ', t) if not re.search('[\u00d0\u00d1\u00d8\u00d9]', x))   # beyond repair
    return re.sub(r'\s+', ' ', t).strip(' -/')
def mov(t):
    t = re.sub(r'\bop\.? ?\d+', '', t, flags=re.I)
    m = MV.search(t)
    if m: v = (m[1] or m[2] or m[3]).lower(); return dict(first=1, second=2, third=3, fourth=4, i=1, ii=2, iii=3, iv=4).get(v) or int(v)

def pdmx(folder):
    for x in csv.DictReader(open(folder / 'PDMX.csv', encoding='utf-8', errors='replace')):
        if x['subset:no_license_conflict'] != 'True' or x['subset:all_valid'] != 'True' or x['tracks'] not in ('0', '6', '0-0') or x['has_lyrics'] == 'True': continue
        t = ' '.join(dict.fromkeys(filter(None, [na(x['title']), na(x['subtitle']), na(x['song_name'])])))
        c = W.composer(na(x['composer_name']) + ' ; ' + na(x['artist_name']), t)
        if not c or BAD.search(W.fold(t)) or int(x['song_length.bars'] or 0) < 6 or '?' * 3 in t: continue
        yield dict(src='pdmx', path=x['mxl'][2:], composer=c, title=na(x['title']) or na(x['song_name']), text=t, stars=float(x['rating'] or 0) if int(x['n_ratings']) > 4 else 0, votes=int(x['n_ratings']), views=int(x['n_views']), licence='CC0' if x['license'] == 'cc-zero' else 'Public domain', easy=bool(EASY.search(t)), arr=bool(ARR.search(t)))
KERN = {'beethoven-piano-sonatas': ('Ludwig van Beethoven', 'edition by Paul Dukas'), 'mozart-piano-sonatas': ('Wolfgang Amadeus Mozart', 'edition of 1878 (complete works)'), 'haydn-keyboard-sonatas': ('Joseph Haydn', 'Universal Edition, 1901'), 'scarlatti-keyboard-sonatas': ('Domenico Scarlatti', 'edition by Alessandro Longo, 1906-1913'), 'joplin': ('Scott Joplin', 'original editions'), 'chopin-mazurkas': ('Frédéric Chopin', 'edition by Karol Mikuli (Schirmer)')}
def kern(folder):
    import html
    for r, (c, ed) in KERN.items():
        for f in sorted((folder / f'craigsapp_{r}' / 'kern').glob('*.krn')):
            h = collections.defaultdict(str)
            for l in f.read_text(errors='replace').splitlines():
                m = re.match(r'!!!([A-Z0-9]+):\s*(.*)', l)
                if m and m[1] not in h: h[m[1]] = re.sub(r'<sup>.*?</sup>|<[^>]+>', '', html.unescape(m[2])).strip()
            if 'ller' in h['COM'] and r.startswith('mozart'): continue
            t = h['OTL']; k = None; mv = re.sub(r'\D', '', h['OMV'] or '')
            if r.startswith('beet'): k = W.SONATAS.get(int(f.stem[6:8]))
            elif r.startswith('mozart'): k = W.key(c, h['SCT1'] or h['SCT'])
            elif r.startswith('chopin'): k = W.key(c, t)
            elif r.startswith('scar'): k = W.key(c, h['SCT'])
            elif r.startswith('haydn'): k = W.key(c, h['SCT'])
            elif r == 'joplin': k = W.famous(c, t)
            yield dict(src='kern', path=str(f), composer=c, title=t, text=t, key=k, mv=int(mv[0]) if mv else None, mark=re.sub(r'\s*\(.*|\.$', '', h['OMD']).strip(), part=f.stem[-1] if r.startswith('mozart') and f.stem[-1].isalpha() else '', edition=ed, stars=5, votes=10 ** 6, views=0, licence='CC BY-NC-SA 4.0', url=f'https://github.com/craigsapp/{r}', easy=False, arr=False)
def trainer(folder):
    for f in sorted((folder / 'musetrainer_library/scores').glob('*.mxl')):
        t = re.sub(r'[_\s]+', ' ', f.stem); c = W.composer('', t) or next((x['composer'] for x in W.FAMOUS if x['rx'] and x['rx'].search(W.fold(t))), None)
        if c and not re.search(r'mariage|spring waltz', t, re.I): yield dict(src='trainer', path=str(f), composer=c, title=t, text=t, stars=4, votes=500, views=0, licence='Public domain', url='https://github.com/musetrainer/library', easy=bool(EASY.search(t)), arr=bool(ARR.search(t)))

def words(t, c):
    t = re.sub(r'\(.*?\)|by .*$|[^\w ]', ' ', W.fold(t)); drop = set(W.fold(c).split()) | set('piano solo the for by de la le los el a an in of and version arr arrangement original classical music sheet full complete j s w l v f e nr no op'.split())
    return '-'.join(w for w in t.split() if w not in drop)[:50]
def check(a):
    os.dup2(os.open(os.devnull, os.O_WRONLY), 2); import engrave as E; global TK
    try: TK
    except NameError: TK = E.toolkit()
    d, f = a
    try: p = E.engrave(f, {}, TK)
    except E.Refused as e: return dict(d, no=re.sub(r'\d+[\d.]*', 'N', str(e)))
    except Exception as e: return dict(d, no='error ' + type(e).__name__)
    R = sum(r[2] == 'R' for r in p['ev']); L = len(p['ev']) - R
    if min(R, L) < 5 or len(p['measures']) < 6: return dict(d, no='too little music')
    h = hashlib.sha1(json.dumps([[round(r[0] * 4), r[3]] for r in p['ev'] if r[6] != 'grace'][:400]).encode()).hexdigest()
    m = p['measures']; mm = collections.Counter('/'.join(map(str, x['m'])) for x in m)
    return dict(d, file=str(f), bars=len(m), notes=sum(len(r[3]) for r in p['ev']), meter=mm.most_common(1)[0][0], sharps=m[0]['k'], fingered=p['fingered'], bpm=p['tempo'], sound=h)

def engraved(jobs, log):
    """check every file in helper processes; a damaged file can crash or stall its helper, which then costs only that file"""
    ver = hashlib.sha1((root / 'tools/engrave.py').read_bytes()).hexdigest()[:8]; done = {}
    if log.exists():
        for l in log.read_text().splitlines():
            x = json.loads(l)
            if x['ver'] == ver: done[x['file']] = x['r']
    todo = [str(f) for _, f in jobs if str(f) not in done]; print(len(todo), 'to engrave', flush=True)
    def helper(files):
        while files:
            p = subprocess.Popen([sys.executable, '-I', __file__, '--check'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); n = 0
            try:
                for f in files:
                    p.stdin.write(f + '\n'); p.stdin.flush(); k = threading.Timer(60, p.kill); k.start(); l = p.stdout.readline(); k.cancel(); n += 1
                    res = json.loads(l) if l else dict(no='crashed or took over a minute'); done[f] = res
                    with lock: log.open('a').write(json.dumps(dict(ver=ver, file=f, r=res)) + '\n')
                    if not l or n >= 150: break
            finally: p.kill(); p.wait()
            files = files[n:]
    import threading; lock = threading.Lock()
    with ThreadPoolExecutor(4) as p: list(p.map(helper, [todo[i::4] for i in range(4)]))
    return [dict(d, **done[str(f)]) for d, f in jobs]
def main(pd, ext, only=''):
    C = list(kern(ext)) + list(trainer(ext)) + list(pdmx(pd)); C = [d for d in C if re.search(only, d['composer'])]
    for d in C:
        c = d['composer']; k = d.pop('key', None) or W.key(c, d['text']); d['title'] = tidy(d['title'])
        if (c, k) not in W.KEYED and not (k or '').startswith('bwv'): k = W.famous(c, d['text']) or k
        if c == 'Johann Sebastian Bach' and k in ('bwva114', 'bwva115'): c = d['composer'] = 'Christian Petzold'
        if d['src'] != 'kern': d['mv'] = mov(d['text'])
        d['key'] = k or 't:' + words(d['title'], c)
    SKIP = {'QmZjz6EuyUKYTfqSDQRc1fds8dnV1vCTPS8yYuHaKaa5bU.mxl'}   # crashes the engraver
    C = [d for d in C if Path(d['path']).name not in SKIP and d['key'] != 't:' and d['title']]
    print(len(C), 'candidates', collections.Counter(d['src'] for d in C), flush=True)
    tmp = pd / 'picked'; tmp.mkdir(exist_ok=True); want = {'mxl/' + d['path'].split('mxl/', 1)[-1]: d for d in C if d['src'] == 'pdmx'}
    if any(not (tmp / Path(n).name).exists() for n in want):
        with tarfile.open(pd / 'mxl.tar.gz', 'r|gz') as t:
            for m in t:
                n = m.name.removeprefix('./')
                if m.isfile() and n in want and m.size < 3e6: (tmp / Path(n).name).write_bytes(t.extractfile(m).read())
    jobs = [(d, f) for d in C for f in [tmp / Path(d['path']).name if d['src'] == 'pdmx' else Path(d['path'])] if f.exists()]; print(len(jobs), 'files', flush=True)
    R = engraved(jobs, pd / 'checked.jsonl')
    print('refused', collections.Counter(d['no'][:60] for d in R if 'no' in d).most_common(12)); R = [d for d in R if 'no' not in d]; print(len(R), 'can be played', flush=True)
    g = collections.defaultdict(list)
    for d in R: g[d['composer'], d['key']].append(d)
    out = root / 'scores/library'; out.mkdir(parents=True, exist_ok=True); old = json.loads((out / 'library.json').read_text()) if only and (out / 'library.json').exists() else []; lib = [d for d in old if not re.search(only, d['composer'])]
    for f in out.iterdir():   # start clean, except for the composers that are not looked at this time
        if f.name not in {d['file'] for d in lib}: f.unlink()
    ids = {d['id'] for d in lib}
    for (c, k), v in sorted(g.items()):
        v.sort(key=lambda d: (d['src'] != 'kern', -(d['stars'] * min(d['votes'], 50) + min(d['views'], 20000) / 200))); seen, n = set(), collections.Counter()
        for d in v:
            slot = 'kern' if d['src'] == 'kern' else 'other'
            if d['sound'] in seen or slot == 'other' and n[slot] >= MAX: continue
            seen.add(d['sound']); n[slot] += 1; f = Path(d['file'])
            i = '-'.join([re.sub(r'[^a-z]', '', W.fold(c).split(' (')[0].split()[-1] if c != 'Johann Strauss II' else 'strauss'), re.sub(r'[^a-z0-9]+', '-', k.removeprefix('t:'))[:30].strip('-'), d['sound'][:4]])
            if i in ids: continue   # the same music under two titles
            ids.add(i); shutil.copy(f, out / (i + f.suffix)); lib.append(dict(id=i, file=i + f.suffix, **{x: y for x, y in d.items() if x not in ('path', 'text', 'file', 'sound', 'votes') and y not in (None, '', False)}))
    assert len({d['id'] for d in lib}) == len(lib), [k for k, n in collections.Counter(d['id'] for d in lib).items() if n > 1]
    (out / 'library.json').write_text('[\n' + ',\n'.join(json.dumps(d, ensure_ascii=False) for d in lib) + '\n]\n')
    print(len(lib), 'scores of', len({(d['composer'], d['key']) for d in lib}), 'pieces', round(sum(f.stat().st_size for f in out.iterdir()) / 1e6, 1), 'MB')
    print('famous pieces:', sum((f['composer'], f['key']) in g for f in W.FAMOUS), 'of', len(W.FAMOUS), '; missing:', [f['title'] for f in W.FAMOUS if (f['composer'], f['key']) not in g])
if sys.argv[1:] == ['--check']:
    pipe = os.fdopen(os.dup(1), 'w'); os.dup2(os.open(os.devnull, os.O_WRONLY), 1)   # the engraver chats on the normal output
    for l in sys.stdin: pipe.write(json.dumps(check(({}, l.strip()))) + '\n'); pipe.flush()
elif __name__ == '__main__': main(Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:])
