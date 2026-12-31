#!/usr/bin/env python3
"""Build the site into dist/ (made anew each time): the page, the sounds, every piece in scores/, and library.json, the list on the front page.
needs: pip install verovio"""
import json, shutil, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(root / 'tools'))
import engrave, score
out = root / 'dist'; shutil.rmtree(out, ignore_errors=True); (out / 'pieces').mkdir(parents=True); P = root / 'player'
page = (P / 'template.html').read_text()
for k, f in dict(RHYTHMS='rhythms.js', LISTEN='listen.js', CHECK='check.js', HOME='home.js', BOOT='boot.js').items():
    assert page.count(f'%%{k}%%') == 1, k
    page = page.replace(f'%%{k}%%', (P / f).read_text())
(out / 'index.html').write_text(page)
for f in ('sw.js', 'drums.json', 'ear.json'): shutil.copy(P / f, out / f)
shutil.copytree(P / 'piano', out / 'piano')
tk = engrave.toolkit(); L = []
for d in sorted((root / 'scores').iterdir()):
    if not (d / 'score.txt').exists(): continue
    s, errs = score.load(d / 'score.txt'); e2, _ = score.validate(s); errs += e2
    if errs: sys.exit('\n'.join([d.name, *errs]))
    (d / 'score.musicxml').write_text(score.musicxml(s)); h = s['head']
    meta = dict(id=d.name, title=h['title'], composer=h['composer'], source=h['source'], licence=h['licence'], **{k.replace('-', '_'): h[k] for k in ('catalogue', 'collection', 'source-url', 'fingering') if k in h})
    if h.get('trills') == 'from above': meta['above'] = 1
    if s.get('tempo'): meta['tempo'] = s['tempo']
    p = engrave.engrave(d / 'score.musicxml', meta, tk)
    if s['measures'][-1]['dacapo']: p['order'] = score.dacapo(s, p.get('order'))
    print(d.name, engrave.save(p, out / 'pieces' / f'{d.name}.json.gz')[1] // 1000, 'KB')
    if d.name[0] == '_': continue   # the test piece is not in the library
    if h['licence'] != 'Public domain': sys.exit(f"{d.name}: only public domain editions may be published (licence: {h['licence']})")
    a = json.loads((d / 'about.json').read_text()) if (d / 'about.json').exists() else {}; m = p['measures']
    if not a.get('added'): sys.exit(f'{d.name}: about.txt with an "added:" date is missing; see .claude/skills/add-piece/SKILL.md')
    L.append(dict(id=d.name, t=h['title'], cat=h.get('catalogue', ''), who=h['composer'], src=h['source'], url=h.get('source-url', ''), b=len({x['n'] for x in m if x['n'] not in ('0', 0, '')}), m='/'.join(map(str, m[1]['m'])), k=m[0]['k'], f=int('fingering' in h), **a))
L.sort(key=lambda x: x['t']); L.sort(key=lambda x: x['added'], reverse=True)   # newest first
(out / 'library.json').write_text(json.dumps(L, ensure_ascii=False, separators=(',', ':')) + '\n')
print(len(L), 'pieces; dist/', round(sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) / 1e6, 1), 'MB')
