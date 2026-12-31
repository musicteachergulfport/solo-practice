#!/usr/bin/env python3
"""Check every picked video with YouTube's own title service and write catalog/videos.json.      usage: python3 -I videos.py"""
import json, sys, time, urllib.error, urllib.request
from pathlib import Path
here = Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(here))
import works as W
out, bad = {}, 0
for p, i, who in W.table('videos.txt', 3):
    try:
        with urllib.request.urlopen(f'https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={i}', timeout=20) as r: d = json.load(r)
    except urllib.error.HTTPError as e: print('GONE', p, i, e.code); bad += 1; continue
    print(p, '|', who, '|', d['title'], '|', d['author_name']); out.setdefault(p, []).append(dict(i=i, n=who, t=d['title'])); time.sleep(.3)
(root / 'catalog').mkdir(exist_ok=True); (root / 'catalog/videos.json').write_text(json.dumps(out, ensure_ascii=False, indent=0) + '\n'); print(sum(map(len, out.values())), 'videos,', bad, 'gone')
