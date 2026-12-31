#!/usr/bin/env python3
"""Build the site into dist/: the page, the sounds, and every piece in scores/.      needs: pip install verovio"""
import json, re, shutil, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(root / 'tools'), str(root / 'tools/catalog')]
import hashlib, os, subprocess
from multiprocessing import Pool
import engrave, score, works as W
out = root / 'dist'; (out / 'pieces').mkdir(parents=True, exist_ok=True); P = root / 'player'
page = (P / 'template.html').read_text()
for k, f in dict(RHYTHMS='rhythms.js', LISTEN='listen.js', CHECK='check.js', FIND='find.js', BOOT='boot.js').items():
    assert page.count(f'%%{k}%%') == 1, k
    page = page.replace(f'%%{k}%%', (P / f).read_text())
(out / 'index.html').write_text(page)
for f in ('sw.js', 'drums.json', 'ear.json'): shutil.copy(P / f, out / f)
shutil.copytree(P / 'piano', out / 'piano', dirs_exist_ok=True)
tk = engrave.toolkit()
for d in sorted((root / 'scores').iterdir()):
    if not (d / 'score.txt').exists(): continue
    s, errs = score.load(d / 'score.txt'); e2, _ = score.validate(s); errs += e2
    if errs: sys.exit('\n'.join([d.name, *errs]))
    (d / 'score.musicxml').write_text(score.musicxml(s)); h = s['head']
    meta = dict(id=d.name, title=h['title'], composer=h['composer'], source=h['source'], licence=h['licence'], **{k.replace('-', '_'): h[k] for k in ('catalogue', 'collection', 'source-url', 'fingering') if k in h})
    if h.get('trills') == 'from above': meta['above'] = 1
    if s.get('tempo'): meta['tempo'] = s['tempo']
    p = engrave.engrave(d / 'score.musicxml', meta, tk); print(d.name, engrave.save(p, out / 'pieces' / f'{d.name}.json.gz')[1] // 1000, 'KB')
    if d.name[0] != '_' and 'catalogue' in h:   # what the catalogue says about our own transcriptions
        c = W.composer(h['composer'], h['title']); m = p['measures']
        (d / 'card.json').write_text(json.dumps(dict(id=d.name, src='own', composer=c, key=W.key(c, h['catalogue']), title=h['title'], label=h.get('label', 'Compared with the printed edition'), edition=h['source'], licence=h['licence'], url=h.get('source-url'), bars=len(m), meter='/'.join(map(str, m[0]['m'])), sharps=m[0]['k'], fingered=p['fingered'], checked=1), ensure_ascii=False, indent=1) + '\n')
subprocess.run([sys.executable, '-I', str(root / 'tools/catalog/index.py')], check=True)
for f in ('find.json', 'titles.json', 'about.json'):
    if (root / 'catalog' / f).exists(): shutil.copy(root / 'catalog' / f, out / f)
# the library: outside scores, engraved once and kept until the score or the importer changes
lib = root / 'scores/library'; stamp = hashlib.sha1((root / 'tools/engrave.py').read_bytes() + engrave.verovio.toolkit().getVersion().encode()).hexdigest()[:10]
def one(d):
    global TK
    o = out / 'pieces' / (d['id'] + '.json.gz'); s = lib / d['file']; key = stamp + hashlib.sha1(s.read_bytes()).hexdigest()[:12]
    if o.exists() and MARKS.get(d['id']) == key: return d['id'], key, 0
    os.dup2(os.open(os.devnull, os.O_WRONLY), 2)
    try: TK
    except NameError: TK = engrave.toolkit()
    engrave.save(engrave.engrave(s, dict(id=d['id'], title=d['title'], composer=d['composer'], licence=d['licence'], source=d.get('edition', ''), work=d['id']), TK), o); return d['id'], key, 1
if (lib / 'library.json').exists():
    mf = out / 'pieces/made.json'   # which score and importer each piece was made from
    if not mf.exists() and subprocess.run(['git', '-C', root, 'rev-parse', '-q', '--verify', 'origin/gh-pages'], capture_output=True).returncode == 0:   # a fresh copy of the project: take the finished pieces from the live site's branch
        a = subprocess.run(['git', '-C', root, 'archive', 'origin/gh-pages', 'pieces'], capture_output=True, check=True).stdout; subprocess.run(['tar', '-x', '-C', out, '--skip-old-files'], input=a, check=True)
    MARKS = json.loads(mf.read_text()) if mf.exists() else {}; L = json.loads((lib / 'library.json').read_text())
    with Pool(max(1, (os.cpu_count() or 2))) as p: R = list(p.imap_unordered(one, L, chunksize=2))
    n = sum(x[2] for x in R); mf.write_text(json.dumps({a: b for a, b, _ in sorted(R)}))
    ids = {d['id'] for d in L} | {d.name for d in (root / 'scores').iterdir()}
    for f in (out / 'pieces').iterdir():
        if f.name.removesuffix('.gz').removesuffix('.json') not in ids and f != mf or f.suffix == '.json' and f != mf: f.unlink()
    print(len(L), 'library scores,', n, 'engraved now')
print('dist/', round(sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) / 1e6, 1), 'MB')
