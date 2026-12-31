#!/usr/bin/env python3
"""Cut the hand percussion for the rhythm section into player/drums.json (shared by all pieces).

usage: make_drums.py <VCSL checkout> <karoryfer.swirly-drums checkout>
Sources, both CC0: github.com/sgossner/VCSL and github.com/sfzinstruments/karoryfer.swirly-drums (djembe).
Every hit stays a separate recording; the player places them, so grooves follow any tempo. needs: numpy imageio-ffmpeg
"""
import base64, glob, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import imageio_ffmpeg, numpy as np
FF, SR = imageio_ffmpeg.get_ffmpeg_exe(), 48000
V, K = Path(sys.argv[1]), Path(sys.argv[2])
C, B, D, F, J = 'Conga/', 'Bongos/', 'Darbuka/', 'Frame Drum/', 'Cajon/'
# stroke: recorded strengths, softest first; the takes of one strength alternate
KIT = {
 'conga': [C+'Conga_HitN_v1*', C+'Conga_HitN_v2*', C+'Conga_HitN_v3*'], 'congaMute': [C+'Conga_HitFM_v1*', C+'Conga_HitFM_v2*'],
 'quinto': [C+'Quinto_HitN_v2*', C+'Quinto_HitN_v3*'], 'quintoMute': [C+'Quinto_HitFM1_v1*', C+'Quinto_HitFM1_v2*'],
 'tumba': [C+'Tumba_HitN_v2*', C+'Tumba_HitN_v4*'],
 'bongoHi': [B+'BongoH_Hit1_v1*', B+'BongoH_Hit1_v2*', B+'BongoH_Hit1_v3*'], 'bongoLo': [B+'BongoL_Hit1_v1*', B+'BongoL_Hit1_v2*', B+'BongoL_Hit1_v3*'],
 'bongoMute': [B+'BongoH_HitMuted1_v1*', B+'BongoH_HitMuted1_v3*'],
 'doum': [D+'Darbuka_1_hit_vl1*', D+'Darbuka_1_hit_vl2*'], 'tek': [D+'Darbuka_2_hit_vl1*', D+'Darbuka_2_hit_vl2*'], 'ka': [D+'Darbuka_3_hit_vl1*', D+'Darbuka_3_hit_vl2*'],
 'cajonLow': [J+'Cajon_hit2_mp*', J+'Cajon_hit3_f_*'], 'cajonSlap': [J+'Cajon_hit1_mp*', J+'Cajon_hit1_f_*', J+'Cajon_hit1_fff*'],
 'frameLow': [F+'HDrumL_Hit_v2*', F+'HDrumL_Hit_v3*'], 'frameMute': [F+'HDrumL_HitMuted_v2*', F+'HDrumL_HitMuted_v3*'], 'frameHi': [F+'HDrumS_Hit_v3*'],
 'djembe': ['@djembe_vl3_*', '@djembe_vl6_*', '@djembe_vl9_*', '@djembe_vl12_*'],
 'shakeDown': ['Shaker, Small/Mid_ShakerHighFaster_Down*'], 'shakeUp': ['Shaker, Small/Mid_ShakerHighFaster_Up*'], 'cabasa': ['Cabasa/Cabasa1_Rub_v1*', 'Cabasa/Cabasa1_Rub_v2*'],
 'clave': ['Claves/Claves1_Hit_v2*', 'Claves/Claves1_Hit_v3*'], 'wood': ['Woodblock/wood_click_pp*', 'Woodblock/wood_click_f_*'],
 'agogoHi': ['Agogo Bells/Agogo_High_v2*', 'Agogo Bells/Agogo_High_v3*'], 'agogoLo': ['Agogo Bells/Agogo_Low_v2*'],
 'bell': ['Cowbells/Cowbell1_Normal_v2*', 'Cowbells/Cowbell1_Normal_v3*'], 'bellMute': ['Cowbells/Cowbell1_Muted_v2*', 'Cowbells/Cowbell1_Muted_v3*'],
 'guiroLong': ['Guiro/Guiro_Fast*'], 'guiroShort': ['Guiro/Guiro_Hit*'],
 'tamb': ['Tambourine 1/Tamb1_Hit_v1*', 'Tambourine 1/Tamb1_Hit_v2*'], 'tambShake': ['Tambourine 2/Tamb2_Shake*'],
 'clap': ['Claps/SoloClap_vl2*', 'Claps/Clap_rr*'],
 'triOpen': ['Triangles/Triangle1_Hit_v2*'], 'triMute': ['Triangles/Triangle1_HitFM_v1*', 'Triangles/Triangle1_hitFM_v2*'],
}
MAXLEN = dict(triOpen=1.6, frameLow=1.2, frameHi=1.0, guiroLong=.7)
def files(p):
    hit = [f for r in (K / 'Samples' if p[0] == '@' else V,) for f in glob.glob(str(r / '**' / p.lstrip('@')), recursive=True) if 'wet' not in f and 'egacy' not in f]
    assert hit, p
    return sorted(hit)[:3]
def cut(f, n):
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    e = np.abs(x).max(1); pk = e.max(); on = max(0, int(np.argmax(e > .014 * pk)) - 24); x = x[on:]; e = e[on:]
    r = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(480) / 480, 'same')); end = np.nonzero(r > r.max() * .004)[0][-1]
    x = x[:min(end, int(MAXLEN.get(n, .8) * SR))]; k = int(len(x) * .3); x[-k:] *= (np.cos(np.linspace(0, np.pi, k))[:, None] + 1) / 2
    lead = min(.05, max(0, int(np.argmax(e > .4 * pk)) / SR - .002))              # shakers swell: put the swell on the beat
    if n == 'guiroLong': lead = 0
    mp3 = subprocess.run([FF, '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-q:a', '4', '-f', 'mp3', '-'], input=(x * .89 / pk).astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return dict(d=base64.b64encode(mp3).decode(), p=round(lead, 4))
jobs = [(n, i, f) for n, ls in KIT.items() for i, p in enumerate(ls) for f in files(p)]
with ThreadPoolExecutor(4) as ex: res = list(ex.map(lambda j: dict(n=j[0], v=j[1], **cut(j[2], j[0])), jobs))
out = Path(__file__).resolve().parent.parent / 'player/drums.json'; out.write_text(json.dumps(res, separators=(',', ':')))
print(len(res), 'hits', round(out.stat().st_size / 1e6, 2), 'MB'); print({r['n']: r['p'] for r in res if r['p'] > .008})
