#!/usr/bin/env python3
"""Prepare the recorded piano, every key at four strengths, as small files in player/piano/. Needed once, not per piece.

usage: make_piano.py player/piano <SplendidGrandPiano checkout>
The player fetches only the recordings a piece needs (index.json says which recording plays which key).
Source: github.com/sfzinstruments/SplendidGrandPiano, a Steinway recorded by AKAI, described there as public domain.
The warm tone and the small room are baked in here (WARM, ROOM). needs: pip install numpy scipy imageio-ffmpeg
"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import imageio_ffmpeg, numpy as np
from scipy.signal import butter, sosfilt
FF, SR = imageio_ffmpeg.get_ffmpeg_exe(), 48000
LAYERS, TOP = ['PP', 'MP', 'MF', 'FF'], [.42, .60, .84, 9]      # recorded strengths and the level each reaches up to (HI in the player)
LONGEST = 9                                                     # seconds kept of each recording
WARM = [(250, 2, 'low'), (3000, -3, 'high')]; WIDTH = .8        # tone: shelf Hz, dB; stereo width
ROOM = dict(rt=1.15, pre=.008, size=.8, bright=.9)
db = lambda x: 10 ** (x / 20)
d, src = Path(sys.argv[1]), Path(sys.argv[2])
d.mkdir(parents=True, exist_ok=True)

# which recording plays each key
have = {f.stem.upper(): f for f in (src / 'Samples').glob('*.flac')}
zone = {}
for i, l in enumerate(LAYERS):
    for a, b, r, n in re.findall(r'lokey=(\d+) hikey=(\d+) pitch_keycenter=(\d+).*?sample=(\S+ \S+)\.\$EXT', (src / 'Data' / f'{l}.txt').read_text()):
        for k in range(int(a), int(b) + 1): zone.setdefault((k, i), (int(r), have[n.upper()]))

files = {(r, l): f for (k, l), (r, f) in zone.items() if 21 <= k <= 108}; need = files

def pcm(f):
    raw = subprocess.run([FF, '-v', 'error', '-i', str(f), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)
def mp3(x, q='4'):
    pk = np.abs(x).max()
    r = subprocess.run([FF, '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-q:a', q, '-f', 'mp3', '-'], input=(x * .89 / pk).astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return r, 20 * np.log10(pk / .89)
def loud(x): return 10 * np.log10((x[:int(.4 * SR)] ** 2).mean())
def shelf(x, f, g, kind): return x + (db(g) - 1) * sosfilt(butter(1, f, kind, fs=SR, output='sos'), x, axis=0)
def cut(key):
    x = pcm(files[key]); a = np.abs(x).max(1); on = int(np.argmax(a > .03 * a.max())); x = x[max(0, on - 150):]
    ld = loud(x); x = x[:int(LONGEST * SR)]
    x = sosfilt(butter(2, 28, 'high', fs=SR, output='sos'), x, axis=0)
    for q in WARM: x = shelf(x, *q)
    m, sd = x.mean(1), (x[:, 0] - x[:, 1]) / 2 * WIDTH; x = np.stack([m + sd, m - sd], 1)
    env = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(4800) / 4800, 'same')); quiet = np.nonzero(env > env.max() * db(-46))[0]
    x = x[:quiet[-1] + 9600]                                    # stop where the string has died away
    x[:96] *= np.linspace(0, 1, 96)[:, None]; k = min(len(x), int(.6 * SR)); x[-k:] *= (np.cos(np.linspace(0, np.pi, k))[:, None] + 1) / 2
    return key, ld, len(x) / SR, *mp3(x)
with ThreadPoolExecutor(4) as ex: res = list(ex.map(cut, sorted(need)))
clips = []
for l in range(4):
    allk = sorted({k for k in files if k[1] == l and 30 <= k[0] <= 90})
    with ThreadPoolExecutor(4) as ex: ld = np.array(list(ex.map(lambda k: loud(pcm(files[k])[max(0, int(np.argmax(np.abs(pcm(files[k])).max(1) > .03 * np.abs(pcm(files[k])).max())) - 150):]), allk)))
    w = np.polyfit([k[0] for k in allk], ld, 2); mid = np.polyval(w, 60)
    for (r, q), y, sec, data, g in res:                         # keep the piano's own bass/treble balance, even out odd notes
        if q == l: (d / f'{r}-{l}.mp3').write_bytes(data); clips.append([r, l, round(float(g + (np.polyval(w, r) - y) * .6 - mid), 2)])

def room(rt, pre, size, bright, rng=np.random.default_rng(2)):
    n = int(SR * rt * 1.2); t = np.arange(n) / SR; o = np.zeros((n, 2))
    edges = [60, 180, 400, 900, 2000, 4000, 7500, 14000]; dec = [1.1, 1.1, 1.05, 1, .88, .68 * bright, .45 * bright]; lv = [.8, 1, 1, .95, .8, .55 * bright, .28 * bright]
    for c in (0, 1):
        for i in range(7): o[:, c] += lv[i] * sosfilt(butter(2, edges[i:i+2], 'band', fs=SR, output='sos'), rng.normal(0, 1, n)) * np.exp(-6.9 * t / (rt * dec[i]))
        o[:, c] *= 1 - np.exp(-t / (.018 * size))
        for j in range(14):                                     # early reflections
            q = int(SR * size * (.009 + .0052 * j + rng.uniform(0, .004))); o[q:q+24, c] += rng.choice([-1, 1]) * 2.2 * np.exp(-j * .16) * np.hanning(24)
    return o / np.sqrt((o ** 2).sum(0))
ir, ig = mp3(room(ROOM['rt'], ROOM['pre'], ROOM['size'], ROOM['bright']), '2')
(d / 'room.mp3').write_bytes(ir)
zones = [[k, l, zone[k, l][0]] for k in range(21, 109) for l in range(4)]
(d / 'index.json').write_text(json.dumps(dict(zones=zones, room=dict(g=round(float(ig), 2), pre=ROOM['pre']), clips=clips), separators=(',', ':')))
print(len(clips), 'recordings', round(sum(r[2] for r in res)), 'seconds', round(sum(f.stat().st_size for f in d.glob('*.mp3')) / 1e6, 1), 'MB')
