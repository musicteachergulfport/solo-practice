#!/usr/bin/env python3
"""Build the site into dist/: the page, the sounds, and every piece in scores/.      needs: pip install verovio"""
import json, re, shutil, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(root / 'tools'))
import engrave, score
out = root / 'dist'; (out / 'pieces').mkdir(parents=True, exist_ok=True); P = root / 'player'
page = (P / 'template.html').read_text()
for k, f in dict(RHYTHMS='rhythms.js', LISTEN='listen.js', CHECK='check.js', BOOT='boot.js').items():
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
    p = engrave.engrave(d / 'score.musicxml', meta, tk); print(d.name, engrave.save(p, out / 'pieces' / f'{d.name}.json')[0] // 1000, 'KB')
print('dist/', round(sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) / 1e6, 1), 'MB')
