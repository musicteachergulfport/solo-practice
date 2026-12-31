#!/usr/bin/env python3
"""One self-contained file with one piece, to try it before it is published.      usage: preview.py <piece> out.html   (after build.py)"""
import base64, gzip, json, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent / 'dist'; piece, out = sys.argv[1:]
p = json.loads(gzip.decompress((D / f'pieces/{piece}.json.gz').read_bytes())); idx = json.loads((D / 'piano/index.json').read_text())
keys = {m + d for e in p['ev'] for m in e[3] for d in ((-2, -1, 0, 1, 2) if e[6] and e[6] != 'grace' else (0,))}
need = sorted({f'piano/{r}-{l}.mp3' for k, l, r in idx['zones'] if k in keys})
files = {f: base64.b64encode((D / f).read_bytes()).decode() for f in ['piano/index.json', 'piano/room.mp3', 'drums.json', 'ear.json', f'pieces/{piece}.json.gz', *need]}
shim = '<script>{const F=%s;window.fetch=async f=>{const s=F[String(f)];if(s==null)return new Response("",{status:404});const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new Response(u)}}window.PIECE=%s</script>\n<script>\nfunction practice' % (json.dumps(files), json.dumps(piece))
h = (D / 'index.html').read_text(); assert h.count('<script>\nfunction practice') == 1
Path(out).write_text(h.replace('<script>\nfunction practice', shim)); print(out, round(Path(out).stat().st_size / 1e6, 1), 'MB')
